import os
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, session, url_for, jsonify
from werkzeug.routing import BuildError
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from db import execute, execute_fetch_one, fetch_all, fetch_one

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("ATLAS_SECRET_KEY", "change-me-before-production")

# File upload configuration
UPLOAD_FOLDER = Path(__file__).parent / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)
app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50MB max


@app.route("/healthz")
def healthz():
    return jsonify({"status": "ok"}), 200


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def get_user_permissions(user_id):
    """Get all permissions for a user based on their job title"""
    # First get the user's display_name
    user = fetch_one(
        "SELECT display_name FROM atlas_app.app_users WHERE app_user_id = %s",
        (user_id,),
    )
    if not user:
        return []
    
    display_name = user.get("display_name", "")
    
    # Then get permissions based on matching display_name with employees
    result = fetch_one(
        """SELECT ARRAY_AGG(p.permission_key) as permissions
           FROM hvo.employees e
           JOIN hvo.people p_person ON e.person_id = p_person.person_id
           LEFT JOIN hvo_admin.job_title_roles jtr ON e.job_title = jtr.job_title
           LEFT JOIN hvo_admin.role_permissions rp ON jtr.role_id = rp.role_id
           LEFT JOIN hvo_admin.permissions p ON rp.permission_id = p.permission_id
           WHERE p_person.first_name = %s OR CONCAT(p_person.first_name, ' ', p_person.last_name) = %s
           LIMIT 1""",
        (display_name, display_name),
    )
    return result.get("permissions") or [] if result else []


def has_permission(permission_key):
    """Decorator to check if user has specific permission"""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("user_id"):
                return redirect(url_for("login"))
            permissions = session.get("permissions", [])
            if permission_key not in permissions:
                flash("You don't have permission to access this feature.", "danger")
                return redirect(url_for("dashboard"))
            return view(*args, **kwargs)
        return wrapped
    return decorator


def safe_table_rows(schema: str, table: str, limit: int = 100):
    allowed = {
        ("workforce", "employees"), ("crm", "clients"), ("crm", "vendors"),
        ("ops", "dispatch_jobs"), ("fleet", "vehicles"), ("fleet", "drones"),
        ("finance", "invoices"), ("training", "courses")
    }
    if (schema, table) not in allowed:
        return [], []
    exists = fetch_one("SELECT to_regclass(%s) AS object_name", (f"{schema}.{table}",))
    if not exists or not exists["object_name"]:
        return [], []
    rows = fetch_all(f'SELECT * FROM "{schema}"."{table}" ORDER BY 1 DESC LIMIT %s', (limit,))
    columns = list(rows[0].keys()) if rows else []
    return rows, columns


def table_exists(regclass_name: str) -> bool:
    row = fetch_one("SELECT to_regclass(%s) AS object_name", (regclass_name,))
    return bool(row and row.get("object_name"))


def _scan_local_assets(root_dir: Path):
    doc_exts = {
        ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".csv", ".txt", ".ppt", ".pptx", ".md"
    }
    image_exts = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg"}
    skip_dirs = {
        ".venv", "__pycache__", ".git", "static", "uploads", "sql", ".vscode", ".idea"
    }

    docs = []
    images = []
    for current_root, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = [d for d in dirnames if d not in skip_dirs]
        current_path = Path(current_root)
        for filename in filenames:
            source = current_path / filename
            ext = source.suffix.lower()
            if ext in doc_exts:
                docs.append(source)
            elif ext in image_exts:
                images.append(source)
    return docs, images


def _next_document_number() -> str:
    year = datetime.now().year
    row = fetch_one(
        """SELECT COALESCE(MAX(CAST(RIGHT(document_number, 5) AS integer)), 0) AS max_seq
           FROM hvo_admin.hvo_documents
           WHERE document_number LIKE %s""",
        (f"HVO-{year}-%",),
    )
    next_seq = (row.get("max_seq", 0) if row else 0) + 1
    return f"HVO-{year}-{next_seq:05d}"


def _load_import_manifests(project_root: Path):
    manifest_dir = project_root / "uploads" / "imports"
    manifest_dir.mkdir(parents=True, exist_ok=True)

    manifests = []
    for manifest_path in sorted(manifest_dir.glob("local_asset_import_*.json"), reverse=True):
        try:
            with open(manifest_path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            data["manifest_file"] = manifest_path.name
            manifests.append(data)
        except Exception:
            manifests.append(
                {
                    "manifest_file": manifest_path.name,
                    "imported_at": "unreadable",
                    "documents_found": 0,
                    "images_found": 0,
                    "documents_copied": 0,
                    "images_copied": 0,
                    "documents_registered_in_db": 0,
                    "errors": ["Could not parse manifest JSON."],
                }
            )
    return manifests


def import_local_assets(project_root: Path, dedupe: bool = False):
    docs, images = _scan_local_assets(project_root)

    docs_dest_root = project_root / "uploads" / "documents" / "imported"
    imgs_dest_root = project_root / "static" / "images" / "imported"
    docs_dest_root.mkdir(parents=True, exist_ok=True)
    imgs_dest_root.mkdir(parents=True, exist_ok=True)

    imported_docs = 0
    imported_images = 0
    skipped_docs = 0
    skipped_images = 0
    db_docs = 0
    skipped_db_docs = 0
    errors = []

    hvo_docs_table = table_exists("hvo_admin.hvo_documents")
    first_user = fetch_one(
        "SELECT app_user_id FROM atlas_app.app_users WHERE active = true ORDER BY created_at ASC LIMIT 1",
        (),
    )
    sender_id = first_user.get("app_user_id") if first_user else None

    existing_doc_paths = set()
    if dedupe and hvo_docs_table:
        try:
            rows = fetch_all(
                """SELECT content FROM hvo_admin.hvo_documents
                   WHERE document_type = 'FILE_IMPORT' AND content LIKE 'Imported from local path:%'""",
                (),
            )
            for row in rows or []:
                content = row.get("content") or ""
                prefix = "Imported from local path: "
                if content.startswith(prefix):
                    existing_doc_paths.add(content[len(prefix):])
        except Exception:
            pass

    for source in docs:
        try:
            rel = source.relative_to(project_root)
            rel_key = rel.as_posix()
            dest = docs_dest_root / rel

            if dedupe and hvo_docs_table and rel_key not in existing_doc_paths:
                existing_row = fetch_one(
                    """SELECT 1 AS found FROM hvo_admin.hvo_documents
                       WHERE document_type = 'FILE_IMPORT' AND content = %s
                       LIMIT 1""",
                    (f"Imported from local path: {rel_key}",),
                )
                if existing_row:
                    existing_doc_paths.add(rel_key)

            if dedupe and rel_key in existing_doc_paths:
                skipped_docs += 1
                skipped_db_docs += 1
                continue

            if dedupe and dest.exists():
                skipped_docs += 1
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, dest)
                imported_docs += 1

            if hvo_docs_table and sender_id:
                inserted = False
                for _ in range(10):
                    document_number = _next_document_number()
                    try:
                        execute(
                            """INSERT INTO hvo_admin.hvo_documents
                               (document_number, document_type, sender_id, subject, content,
                                classification_level, include_logo, needs_approval, approval_status)
                               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                            (
                                document_number,
                                "FILE_IMPORT",
                                sender_id,
                                source.name,
                                f"Imported from local path: {rel_key}",
                                "STANDARD",
                                True,
                                False,
                                "PENDING",
                            ),
                        )
                        db_docs += 1
                        existing_doc_paths.add(rel_key)
                        inserted = True
                        break
                    except Exception as e:
                        if "hvo_documents_document_number_key" not in str(e):
                            raise
                if not inserted:
                    errors.append(f"{source.name}: unable to allocate unique document number after retries")
        except Exception as e:
            errors.append(f"{source.name}: {str(e)}")

    for source in images:
        try:
            rel = source.relative_to(project_root)
            dest = imgs_dest_root / rel
            if dedupe and dest.exists():
                skipped_images += 1
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, dest)
                imported_images += 1
        except Exception as e:
            errors.append(f"{source.name}: {str(e)}")

    manifest_dir = project_root / "uploads" / "imports"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = manifest_dir / f"local_asset_import_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(manifest_path, "w", encoding="utf-8") as handle:
        json.dump(
            {
                "imported_at": datetime.now(timezone.utc).isoformat(),
                "project_root": str(project_root),
                "documents_found": len(docs),
                "images_found": len(images),
                "documents_copied": imported_docs,
                "images_copied": imported_images,
                "documents_skipped": skipped_docs,
                "images_skipped": skipped_images,
                "documents_registered_in_db": db_docs,
                "documents_skipped_db_dedupe": skipped_db_docs,
                "dedupe_enabled": dedupe,
                "errors": errors,
            },
            handle,
            indent=2,
        )

    return {
        "documents_found": len(docs),
        "images_found": len(images),
        "documents_copied": imported_docs,
        "images_copied": imported_images,
        "documents_skipped": skipped_docs,
        "images_skipped": skipped_images,
        "documents_registered_in_db": db_docs,
        "documents_skipped_db_dedupe": skipped_db_docs,
        "dedupe_enabled": dedupe,
        "errors": errors,
        "manifest_path": str(manifest_path),
    }


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        try:
            user = fetch_one(
                "SELECT app_user_id, username, display_name, password_hash, active "
                "FROM atlas_app.app_users WHERE lower(username)=lower(%s)",
                (username,),
            )
            if not user or not user["active"] or not check_password_hash(user["password_hash"], password):
                flash("The username or password was not accepted.", "danger")
            else:
                session.clear()
                session["user_id"] = str(user["app_user_id"])
                session["display_name"] = user["display_name"]

                # Fetch user's role and job title by matching display_name with employees
                user_info = fetch_one(
                    """SELECT e.job_title, jtr.role_id
                       FROM hvo.employees e
                       JOIN hvo.people p ON e.person_id = p.person_id
                       LEFT JOIN hvo_admin.job_title_roles jtr ON e.job_title = jtr.job_title
                       WHERE p.first_name = %s OR CONCAT(p.first_name, ' ', p.last_name) = %s
                       LIMIT 1""",
                    (user["display_name"], user["display_name"]),
                )

                if user_info:
                    session["job_title"] = user_info.get("job_title", "")
                    session["role_id"] = str(user_info.get("role_id", "")) if user_info.get("role_id") else None

                # Fetch and store user's permissions
                permissions = get_user_permissions(user["app_user_id"])
                session["permissions"] = permissions if permissions else []

                execute("UPDATE atlas_app.app_users SET last_login_at=clock_timestamp() WHERE app_user_id=%s", (user["app_user_id"],))
                return redirect(url_for("dashboard"))
        except Exception:
            app.logger.exception("Login failed due to backend error")
            flash("Login is temporarily unavailable. Please contact support.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_required
def dashboard():
    cards = []
    targets = [
        ("Employees", "workforce.employees", "employees"),
        ("Clients", "crm.clients", "clients"),
        ("Vendors", "crm.vendors", "vendors"),
        ("Dispatch Jobs", "ops.dispatch_jobs", "dispatch_dashboard"),
        ("Vehicles", "fleet.vehicles", "fleet"),
        ("Drones", "fleet.drones", "drones"),
    ]
    for label, regclass_name, endpoint in targets:
        exists = fetch_one("SELECT to_regclass(%s) AS object_name", (regclass_name,))
        count = 0
        status = "Not installed"
        if exists and exists["object_name"]:
            row = fetch_one(f"SELECT count(*) AS total FROM {regclass_name}")
            count = row["total"] if row else 0
            status = "Connected"
        cards.append({"label": label, "count": count, "status": status, "endpoint": endpoint})
    db_now = fetch_one("SELECT current_database() AS database_name, current_timestamp AS server_time")
    return render_template("dashboard.html", cards=cards, db_now=db_now)


def table_page(schema, table, title, description):
    rows, columns = safe_table_rows(schema, table)
    return render_template("table.html", title=title, description=description, rows=rows, columns=columns)


@app.route("/admin/system-status")
@login_required
def admin_system_status():
    """Show which database modules are installed and connected."""
    checks = [
        ("atlas_app Users", "atlas_app.app_users"),
        ("ChatGPT Conversations", "chatgpt.conversations"),
        ("HR Employees", "hvo.employees"),
        ("Workforce Qualifications", "workforce.qualification_catalog"),
        ("Procurement Vendors", "procurement.vendors"),
        ("Procurement Equipment", "procurement.equipment_inventory"),
        ("Messaging Conversations", "hvo.messages_conversations"),
        ("HVO Equipment Assignments", "hvo.equipment_assignments"),
    ]

    modules = []
    for label, regclass_name in checks:
        exists = fetch_one("SELECT to_regclass(%s) AS object_name", (regclass_name,))
        installed = bool(exists and exists.get("object_name"))
        count = None
        if installed:
            row = fetch_one(f"SELECT count(*) AS total FROM {regclass_name}")
            count = row["total"] if row else 0
        modules.append({
            "label": label,
            "object_name": regclass_name,
            "installed": installed,
            "count": count,
        })

    missing_count = sum(1 for module in modules if not module["installed"])
    return render_template("system_status.html", modules=modules, missing_count=missing_count)


@app.route("/admin/setup-center", methods=["GET", "POST"])
@login_required
def admin_setup_center():
    """Operational setup center for one-click bootstrap and diagnostics."""
    run_output = None
    run_failed = False

    if request.method == "POST" and request.form.get("action") == "run_bootstrap":
        project_dir = Path(__file__).parent
        setup_script = project_dir / "setup_database.py"
        try:
            result = subprocess.run(
                [sys.executable, str(setup_script)],
                cwd=str(project_dir),
                check=False,
                capture_output=True,
                text=True,
            )
            combined = (result.stdout or "") + ("\n" + result.stderr if result.stderr else "")
            run_output = combined[-12000:] if combined else "No output returned."
            run_failed = result.returncode != 0
            if run_failed:
                flash("Setup bootstrap finished with errors. Review output below.", "warning")
            else:
                flash("Setup bootstrap completed successfully.", "success")
        except Exception as e:
            run_failed = True
            run_output = str(e)
            flash("Failed to launch setup bootstrap.", "danger")

    checks = [
        ("Atlas Users", "atlas_app.app_users"),
        ("ChatGPT Conversations", "chatgpt.conversations"),
        ("HR Employees", "hvo.employees"),
        ("Messaging", "hvo.messages_conversations"),
        ("RBAC Permissions", "hvo_admin.permissions"),
        ("Document System", "hvo_admin.hvo_documents"),
        ("Procurement Vendors", "procurement.vendors"),
        ("Equipment Inventory", "hvo.equipment"),
    ]

    readiness = []
    for label, object_name in checks:
        installed = table_exists(object_name)
        count = None
        if installed:
            row = fetch_one(f"SELECT count(*) AS total FROM {object_name}")
            count = row["total"] if row else 0
        readiness.append({"label": label, "object_name": object_name, "installed": installed, "count": count})

    return render_template(
        "setup_center.html",
        readiness=readiness,
        run_output=run_output,
        run_failed=run_failed,
    )


@app.route("/admin/bootstrap-users", methods=["GET", "POST"])
@login_required
def admin_bootstrap_users():
    """Create or refresh admin and optional test accounts."""
    if request.method == "POST":
        admin_username = request.form.get("admin_username", "").strip()
        admin_display_name = request.form.get("admin_display_name", "").strip() or admin_username
        admin_password = request.form.get("admin_password", "")
        create_test = request.form.get("create_test_users") == "on"
        test_password = request.form.get("test_password", "")

        if not admin_username or not admin_password:
            flash("Admin username and password are required.", "danger")
            return redirect(url_for("admin_bootstrap_users"))
        if len(admin_password) < 10:
            flash("Admin password must be at least 10 characters.", "danger")
            return redirect(url_for("admin_bootstrap_users"))

        execute(
            """INSERT INTO atlas_app.app_users(username, display_name, password_hash, active)
               VALUES (%s, %s, %s, true)
               ON CONFLICT (username)
               DO UPDATE SET display_name = excluded.display_name,
                            password_hash = excluded.password_hash,
                            active = true,
                            updated_at = clock_timestamp()""",
            (admin_username, admin_display_name, generate_password_hash(admin_password)),
        )
        created = 1

        if create_test:
            if len(test_password) < 10:
                flash("Test user password must be at least 10 characters.", "danger")
                return redirect(url_for("admin_bootstrap_users"))
            test_users = [
                ("atlas_hr", "HR Manager"),
                ("atlas_ops", "Ops Lead"),
                ("atlas_staff", "Field Staff"),
            ]
            for username, display_name in test_users:
                execute(
                    """INSERT INTO atlas_app.app_users(username, display_name, password_hash, active)
                       VALUES (%s, %s, %s, true)
                       ON CONFLICT (username)
                       DO UPDATE SET display_name = excluded.display_name,
                                    password_hash = excluded.password_hash,
                                    active = true,
                                    updated_at = clock_timestamp()""",
                    (username, display_name, generate_password_hash(test_password)),
                )
            created += len(test_users)

        flash(f"Bootstrap complete. {created} account(s) created or refreshed.", "success")
        return redirect(url_for("admin_bootstrap_users"))

    users = fetch_all(
        "SELECT username, display_name, active, created_at, last_login_at FROM atlas_app.app_users ORDER BY created_at DESC",
        (),
    )
    return render_template("bootstrap_users.html", users=users or [])


@app.route("/admin/route-checklist")
@login_required
def admin_route_checklist():
    """Route-by-route click test checklist for key modules."""
    routes = [
        ("Dashboard", "dashboard", None),
        ("Employees", "employees", "hvo.employees"),
        ("Clients", "clients", "hvo.clients"),
        ("HVO Vendors", "vendors", "hvo.vendors"),
        ("Dispatch", "dispatch_dashboard", "procurement.drone_bays"),
        ("Equipment", "hvo_equipment_list", "hvo.equipment"),
        ("Certifications", "certifications_list", "procurement.certifications"),
        ("Messages", "messages_inbox", "hvo.messages_conversations"),
        ("Conversations", "conversations_list", "chatgpt.conversations"),
        ("Projects", "projects_list", "chatgpt.projects"),
        ("Employee Portal", "employee_portal", "hr.employees"),
        ("System Status", "admin_system_status", None),
        ("Setup Center", "admin_setup_center", None),
        ("Asset Import", "admin_import_local_assets", None),
    ]

    checklist = []
    for label, endpoint, required_table in routes:
        route_ok = True
        url = None
        try:
            url = url_for(endpoint)
        except BuildError:
            route_ok = False
        table_ok = True
        if required_table:
            table_ok = table_exists(required_table)
        checklist.append(
            {
                "label": label,
                "endpoint": endpoint,
                "url": url,
                "route_ok": route_ok,
                "required_table": required_table,
                "table_ok": table_ok,
                "ready": route_ok and table_ok,
            }
        )

    ready_count = sum(1 for item in checklist if item["ready"])
    return render_template("route_checklist.html", checklist=checklist, ready_count=ready_count)


@app.route("/admin/import-local-assets", methods=["GET", "POST"])
@login_required
def admin_import_local_assets():
    """Import documents and images from the project folder into web-ready locations."""
    project_root = Path(__file__).parent
    docs, images = _scan_local_assets(project_root)
    result = None

    if request.method == "POST":
        dedupe = request.form.get("dedupe") == "on"
        result = import_local_assets(project_root, dedupe=dedupe)
        flash(
            f"Imported {result['documents_copied']} document(s) and {result['images_copied']} image(s).",
            "success",
        )
        if result.get("documents_skipped") or result.get("images_skipped"):
            flash(
                f"Skipped {result['documents_skipped']} document(s) and {result['images_skipped']} image(s) via dedupe.",
                "info",
            )
        if result["documents_registered_in_db"]:
            flash(f"Registered {result['documents_registered_in_db']} document record(s) in database.", "info")
        if result["errors"]:
            flash(f"Import completed with {len(result['errors'])} error(s).", "warning")

    return render_template(
        "import_local_assets.html",
        docs_found=len(docs),
        images_found=len(images),
        result=result,
    )


@app.route("/admin/import-local-assets/history")
@login_required
def admin_import_local_assets_history():
    project_root = Path(__file__).parent
    manifests = _load_import_manifests(project_root)
    return render_template("import_local_assets_history.html", manifests=manifests)


@app.route("/admin/import-local-assets/history/<manifest_name>")
@login_required
def admin_import_local_assets_history_detail(manifest_name):
    if not manifest_name.startswith("local_asset_import_") or not manifest_name.endswith(".json"):
        flash("Invalid manifest file.", "danger")
        return redirect(url_for("admin_import_local_assets_history"))

    project_root = Path(__file__).parent
    manifest_path = project_root / "uploads" / "imports" / manifest_name
    if not manifest_path.exists():
        flash("Manifest not found.", "danger")
        return redirect(url_for("admin_import_local_assets_history"))

    with open(manifest_path, "r", encoding="utf-8") as handle:
        manifest = json.load(handle)
    manifest["manifest_file"] = manifest_name
    return render_template("import_local_assets_history_detail.html", manifest=manifest)


@app.cli.command("import-local-assets")
def import_local_assets_cli():
    """CLI entrypoint for local asset import."""
    project_root = Path(__file__).parent
    result = import_local_assets(project_root, dedupe=True)
    print(json.dumps(result, indent=2))


@app.route("/employees")
@login_required
def employees():
    rows = fetch_all(
        """SELECT e.employee_id, e.employee_number, e.job_title, e.department,
                  e.employment_status, e.employment_category, e.hire_date,
                  e.is_veteran, e.veteran_branch,
                  p.first_name, p.last_name, p.email, p.phone
           FROM hvo.employees e
           JOIN hvo.people p ON e.person_id = p.person_id
           ORDER BY p.last_name, p.first_name""",
        (),
    )
    return render_template("employees.html", employees=rows or [])


@app.route("/employees/<employee_id>")
@login_required
def employee_detail(employee_id):
    emp = fetch_one(
        """SELECT e.*, p.first_name, p.last_name, p.email, p.phone,
                  p.date_of_birth, p.preferred_name
           FROM hvo.employees e
           JOIN hvo.people p ON e.person_id = p.person_id
           WHERE e.employee_id = %s""",
        (employee_id,),
    )
    if not emp:
        flash("Employee not found.", "danger")
        return redirect(url_for("employees"))
    return render_template("employee_detail.html", emp=emp)


@app.route("/employees/<employee_id>/edit", methods=["POST"])
@login_required
def employee_edit(employee_id):
    execute(
        """UPDATE hvo.employees SET
               job_title = %s,
               department = %s,
               employment_category = %s,
               employment_status = %s,
               is_veteran = %s,
               veteran_branch = %s,
               veteran_notes = %s,
               updated_at = now()
           WHERE employee_id = %s""",
        (
            request.form.get("job_title"),
            request.form.get("department"),
            request.form.get("employment_category"),
            request.form.get("employment_status"),
            request.form.get("is_veteran") == "on",
            request.form.get("veteran_branch") or None,
            request.form.get("veteran_notes") or None,
            employee_id,
        ),
    )
    flash("Employee updated.", "success")
    return redirect(url_for("employee_detail", employee_id=employee_id))

@app.route("/clients")
@login_required
def clients():
    rows = fetch_all(
        """SELECT v.client_id, o.display_name, o.legal_name, o.phone, o.email, o.website,
                  o.address_line1, o.address_line2, o.city, o.state_province, o.postal_code,
                  o.is_active, v.client_code, v.status, v.notes,
                  p.first_name || ' ' || p.last_name AS contact_name,
                  cc.title AS contact_title
           FROM hvo.clients v
           JOIN hvo.organizations o ON v.organization_id = o.organization_id
           LEFT JOIN hvo.client_contacts cc ON cc.client_id = v.client_id AND cc.is_primary = TRUE
           LEFT JOIN hvo.people p ON cc.person_id = p.person_id
           ORDER BY o.display_name""",
        (),
    )
    return render_template("clients.html", clients=rows or [])


@app.route("/clients/<client_id>")
@login_required
def client_detail(client_id):
    client = fetch_one(
        """SELECT v.*, o.display_name, o.legal_name, o.phone, o.email, o.website,
                  o.address_line1, o.address_line2, o.city, o.state_province, o.postal_code
           FROM hvo.clients v
           JOIN hvo.organizations o ON v.organization_id = o.organization_id
           WHERE v.client_id = %s""",
        (client_id,),
    )
    if not client:
        flash("Client not found.", "danger")
        return redirect(url_for("clients"))

    contacts = fetch_all(
        """SELECT p.first_name, p.last_name, p.email, p.phone, cc.title
           FROM hvo.client_contacts cc
           JOIN hvo.people p ON cc.person_id = p.person_id
           WHERE cc.client_id = %s
           ORDER BY cc.is_primary DESC""",
        (client_id,),
    )

    purchases = fetch_all(
        """SELECT ei.equipment_name, et.type_name, ei.model_number, ei.serial_number,
                  ei.purchase_date, ei.purchase_cost, ei.status
           FROM procurement.equipment_inventory ei
           JOIN procurement.equipment_types et ON ei.equipment_type_id = et.equipment_type_id
           JOIN procurement.vendors pv ON ei.vendor_id = pv.vendor_id
           JOIN hvo.organizations o ON o.display_name = pv.vendor_name
           JOIN hvo.clients cl ON cl.organization_id = o.organization_id
           WHERE cl.client_id = %s
           ORDER BY ei.purchase_date DESC""",
        (client_id,),
    )

    return render_template("client_detail.html", client=client,
                         contacts=contacts or [], purchases=purchases or [])

@app.route("/hvo-vendors")
@login_required
def vendors():
    rows = fetch_all(
        """SELECT v.vendor_id, o.display_name, o.legal_name, o.phone, o.email, o.website,
                  o.address_line1, o.city, o.state_province, o.postal_code,
                  o.is_active, v.vendor_code, v.status, v.service_categories, v.notes,
                  p.first_name || ' ' || p.last_name AS contact_name,
                  vc.title AS contact_title
           FROM hvo.vendors v
           JOIN hvo.organizations o ON v.organization_id = o.organization_id
           LEFT JOIN hvo.vendor_contacts vc ON vc.vendor_id = v.vendor_id AND vc.is_primary = TRUE
           LEFT JOIN hvo.people p ON vc.person_id = p.person_id
           ORDER BY o.display_name""",
        (),
    )
    return render_template("hvo_vendors.html", vendors=rows or [])


@app.route("/hvo-vendors/<vendor_id>")
@login_required
def hvo_vendor_detail(vendor_id):
    vendor = fetch_one(
        """SELECT v.*, o.display_name, o.legal_name, o.phone, o.email, o.website,
                  o.address_line1, o.address_line2, o.city, o.state_province, o.postal_code
           FROM hvo.vendors v
           JOIN hvo.organizations o ON v.organization_id = o.organization_id
           WHERE v.vendor_id = %s""",
        (vendor_id,),
    )
    if not vendor:
        flash("Vendor not found.", "danger")
        return redirect(url_for("vendors"))

    contacts = fetch_all(
        """SELECT p.first_name, p.last_name, p.email, p.phone, vc.title
           FROM hvo.vendor_contacts vc
           JOIN hvo.people p ON vc.person_id = p.person_id
           WHERE vc.vendor_id = %s
           ORDER BY vc.is_primary DESC""",
        (vendor_id,),
    )

    purchases = fetch_all(
        """SELECT ei.equipment_name, et.type_name, ei.model_number, ei.serial_number,
                  ei.purchase_date, ei.purchase_cost, ei.status
           FROM procurement.equipment_inventory ei
           JOIN procurement.equipment_types et ON ei.equipment_type_id = et.equipment_type_id
           JOIN procurement.vendors pv ON ei.vendor_id = pv.vendor_id
           JOIN hvo.organizations o ON o.display_name = pv.vendor_name
           JOIN hvo.vendors hv ON hv.organization_id = o.organization_id
           WHERE hv.vendor_id = %s
           ORDER BY ei.purchase_date DESC""",
        (vendor_id,),
    )

    return render_template("hvo_vendor_detail.html", vendor=vendor,
                         contacts=contacts or [], purchases=purchases or [])

@app.route("/dispatch-legacy")
@login_required
def dispatch_legacy():
    return table_page("ops", "dispatch_jobs", "Dispatch Board", "Scheduled and active operational jobs")

@app.route("/fleet")
@login_required
def fleet(): return table_page("fleet", "vehicles", "Fleet", "Vehicle inventory and operational status")

@app.route("/drones")
@login_required
def drones(): return table_page("fleet", "drones", "Drone Fleet", "Aircraft inventory, identifiers, and readiness")

@app.route("/clock", methods=["GET", "POST"])
@login_required
def clock():
    user_id = session["user_id"]
    if request.method == "POST":
        action = request.form.get("action")
        if action not in {"clock_in", "clock_out"}:
            flash("Unknown clock action.", "danger")
        else:
            execute(
                "INSERT INTO atlas_app.clock_events(app_user_id,event_type,event_time,source) VALUES (%s,%s,clock_timestamp(),'web')",
                (user_id, action),
            )
            flash("Clock event recorded.", "success")
            return redirect(url_for("clock"))
    events = fetch_all(
        "SELECT event_type,event_time,source FROM atlas_app.clock_events "
        "WHERE app_user_id=%s ORDER BY event_time DESC LIMIT 25",
        (user_id,),
    )
    return render_template("clock.html", events=events)


@app.cli.command("create-admin")
def create_admin():
    username = input("Admin username: ").strip()
    display_name = input("Display name: ").strip() or username
    password = input("Admin password: ")
    if len(password) < 10:
        raise SystemExit("Password must contain at least 10 characters.")
    execute(
        "INSERT INTO atlas_app.app_users(username,display_name,password_hash,active) VALUES (%s,%s,%s,true) "
        "ON CONFLICT(username) DO UPDATE SET display_name=excluded.display_name,password_hash=excluded.password_hash,active=true",
        (username, display_name, generate_password_hash(password)),
    )
    print("Atlas administrator created or updated.")


# ============================================================================
# ChatGPT Conversations Import Feature
# ============================================================================

@app.route("/conversations")
@login_required
def conversations_list():
    """Display all imported conversations for the user"""
    user_id = session["user_id"]
    conversations = fetch_all(
        """SELECT c.conversation_id, c.title, c.description, c.imported_at,
                  COUNT(m.message_id) as message_count
           FROM chatgpt.conversations c
           LEFT JOIN chatgpt.messages m ON c.conversation_id = m.conversation_id
           WHERE c.user_id = %s
           GROUP BY c.conversation_id
           ORDER BY c.imported_at DESC""",
        (user_id,),
    )
    return render_template("conversations.html", conversations=conversations or [])


@app.route("/conversations/<conversation_id>")
@login_required
def conversation_detail(conversation_id):
    """View a specific conversation with all messages"""
    user_id = session["user_id"]
    
    # Verify user owns this conversation
    conv = fetch_one(
        "SELECT * FROM chatgpt.conversations WHERE conversation_id=%s AND user_id=%s",
        (conversation_id, user_id),
    )
    if not conv:
        flash("Conversation not found.", "danger")
        return redirect(url_for("conversations_list"))
    
    messages = fetch_all(
        "SELECT * FROM chatgpt.messages WHERE conversation_id=%s ORDER BY message_index ASC",
        (conversation_id,),
    )
    
    return render_template("conversation_detail.html", conversation=conv, messages=messages or [])


@app.route("/conversations/import", methods=["GET", "POST"])
@login_required
def import_conversations():
    """Handle ChatGPT conversation file uploads"""
    if request.method == "POST":
        user_id = session["user_id"]
        
        if "files" not in request.files or not request.files.getlist("files"):
            flash("No files selected.", "warning")
            return redirect(url_for("import_conversations"))
        
        files = request.files.getlist("files")
        imported_count = 0
        errors = []
        
        for file in files:
            if not file.filename.endswith((".json", ".txt")):
                errors.append(f"{file.filename}: Only JSON and TXT files supported")
                continue
            
            try:
                content = file.read().decode("utf-8")
                data = json.loads(content)
                
                # Import the conversation
                result = import_chatgpt_data(user_id, data, file.filename)
                if result:
                    imported_count += 1
                else:
                    errors.append(f"{file.filename}: Invalid format")
                    
            except Exception as e:
                errors.append(f"{file.filename}: {str(e)}")
        
        if imported_count > 0:
            flash(f"Successfully imported {imported_count} conversation(s).", "success")
        if errors:
            for error in errors:
                flash(error, "warning")
        
        return redirect(url_for("conversations_list"))
    
    return render_template("import_conversations.html")


@app.route("/projects")
@login_required
def projects_list():
    """Display all projects"""
    user_id = session["user_id"]
    projects = fetch_all(
        """SELECT p.project_id, p.name, p.description, p.created_at,
                  COUNT(DISTINCT pc.conversation_id) as conversation_count
           FROM chatgpt.projects p
           LEFT JOIN chatgpt.project_conversations pc ON p.project_id = pc.project_id
           WHERE p.user_id = %s
           GROUP BY p.project_id
           ORDER BY p.created_at DESC""",
        (user_id,),
    )
    return render_template("projects.html", projects=projects or [])


@app.route("/projects/create", methods=["GET", "POST"])
@login_required
def create_project():
    """Create a new project"""
    if request.method == "POST":
        user_id = session["user_id"]
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        
        if not name:
            flash("Project name is required.", "warning")
            return redirect(url_for("create_project"))
        
        execute(
            "INSERT INTO chatgpt.projects(user_id, name, description) VALUES (%s, %s, %s)",
            (user_id, name, description or None),
        )
        flash(f"Project '{name}' created successfully.", "success")
        return redirect(url_for("projects_list"))
    
    return render_template("create_project.html")


@app.route("/projects/<project_id>")
@login_required
def project_detail(project_id):
    """View project details with associated conversations"""
    user_id = session["user_id"]
    
    project = fetch_one(
        "SELECT * FROM chatgpt.projects WHERE project_id=%s AND user_id=%s",
        (project_id, user_id),
    )
    if not project:
        flash("Project not found.", "danger")
        return redirect(url_for("projects_list"))
    
    conversations = fetch_all(
        """SELECT c.conversation_id, c.title, c.description, c.imported_at,
                  COUNT(m.message_id) as message_count
           FROM chatgpt.conversations c
           JOIN chatgpt.project_conversations pc ON c.conversation_id = pc.conversation_id
           WHERE pc.project_id = %s
           GROUP BY c.conversation_id
           ORDER BY c.imported_at DESC""",
        (project_id,),
    )
    
    return render_template("project_detail.html", project=project, conversations=conversations or [])


@app.route("/api/import-status", methods=["POST"])
@login_required
def import_status():
    """API endpoint to check import progress"""
    user_id = session["user_id"]
    total = fetch_one(
        "SELECT COUNT(*) as count FROM chatgpt.conversations WHERE user_id=%s",
        (user_id,),
    )
    total_messages = fetch_one(
        """SELECT COUNT(*) as count FROM chatgpt.messages m
           JOIN chatgpt.conversations c ON m.conversation_id = c.conversation_id
           WHERE c.user_id=%s""",
        (user_id,),
    )
    
    return jsonify({
        "total_conversations": total["count"] if total else 0,
        "total_messages": total_messages["count"] if total_messages else 0,
    })


def import_chatgpt_data(user_id, data, filename):
    """
    Import ChatGPT conversation data from JSON export
    Handles both single conversation and bulk exports
    """
    try:
        # Handle different ChatGPT export formats
        if isinstance(data, list):
            # Array of conversations
            for conv in data:
                _import_single_conversation(user_id, conv)
            return True
        elif isinstance(data, dict):
            # Single conversation or wrapped format
            if "conversations" in data:
                for conv in data["conversations"]:
                    _import_single_conversation(user_id, conv)
                return True
            else:
                # Assume it's a single conversation
                return _import_single_conversation(user_id, data)
        return False
    except Exception as e:
        print(f"Import error: {str(e)}")
        return False


def _import_single_conversation(user_id, conv_data):
    """Import a single conversation"""
    try:
        # Extract conversation metadata
        title = conv_data.get("title", "Untitled Conversation")
        chatgpt_id = conv_data.get("id", "")
        
        # Insert conversation
        result = execute_fetch_one(
            """INSERT INTO chatgpt.conversations
               (user_id, title, chatgpt_conversation_id, description, metadata)
               VALUES (%s, %s, %s, %s, %s)
               RETURNING conversation_id""",
            (user_id, title, chatgpt_id, None, json.dumps(conv_data.get("metadata", {}))),
        )
        
        if not result:
            return False
        
        conversation_id = result["conversation_id"]
        
        # Import messages
        messages = conv_data.get("messages", [])
        for index, msg in enumerate(messages):
            if not msg.get("content"):
                continue
            
            role = msg.get("role", "user")
            if role not in ["user", "assistant", "system"]:
                role = "user"
            
            execute(
                """INSERT INTO chatgpt.messages
                   (conversation_id, role, content, message_index, created_at, metadata)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (
                    conversation_id,
                    role,
                    msg.get("content", ""),
                    index,
                    msg.get("created_at"),
                    json.dumps(msg.get("metadata", {})),
                ),
            )
        
        return True
    except Exception as e:
        print(f"Single conversation import error: {str(e)}")
        return False


# ============================================================================
# MODULE 030: VENDOR MANAGEMENT, CERTIFICATIONS & EQUIPMENT
# ============================================================================

# VENDOR MANAGEMENT
@app.route("/vendors")
@login_required
def vendors_list():
    """List all vendors"""
    vendors = fetch_all(
        """SELECT v.vendor_id, v.vendor_name, vc.category_name, v.city, v.state,
                  v.phone, v.performance_rating, v.is_active
           FROM procurement.vendors v
           JOIN procurement.vendor_categories vc ON v.category_id = vc.category_id
           ORDER BY v.vendor_name""",
        (),
    )
    return render_template("vendors.html", vendors=vendors or [])


@app.route("/vendors/<vendor_id>")
@login_required
def vendor_detail(vendor_id):
    """View vendor details"""
    vendor = fetch_one(
        """SELECT v.*, vc.category_name
           FROM procurement.vendors v
           JOIN procurement.vendor_categories vc ON v.category_id = vc.category_id
           WHERE v.vendor_id = %s""",
        (vendor_id,),
    )
    
    if not vendor:
        flash("Vendor not found.", "danger")
        return redirect(url_for("vendors_list"))
    
    services = fetch_all(
        "SELECT * FROM procurement.vendor_services WHERE vendor_id = %s",
        (vendor_id,),
    )
    
    certifications = fetch_all(
        """SELECT vc.*, c.certification_name, c.certification_code
           FROM procurement.vendor_certifications vc
           JOIN procurement.certifications c ON vc.certification_id = c.certification_id
           WHERE vc.vendor_id = %s""",
        (vendor_id,),
    )
    
    performance = fetch_all(
        """SELECT * FROM procurement.vendor_performance 
           WHERE vendor_id = %s ORDER BY evaluation_date DESC LIMIT 10""",
        (vendor_id,),
    )
    
    return render_template("vendor_detail.html", vendor=vendor, services=services or [],
                         certifications=certifications or [], performance=performance or [])


@app.route("/equipment")
@login_required
def equipment_list():
    """List all equipment with vendor and assignment info"""
    equipment = fetch_all(
        """SELECT ei.equipment_id, ei.equipment_name, ei.model_number, ei.serial_number,
                  ei.manufacturer, ei.purchase_date, ei.purchase_cost, ei.status,
                  ei.current_location, ei.warranty_expiration,
                  et.type_name,
                  pv.vendor_id, pv.vendor_name,
                  db.bay_name,
                  ve.vehicle_id, fl.unit_number || ' ' || fl.make || ' ' || fl.model AS vehicle_name
           FROM procurement.equipment_inventory ei
           JOIN procurement.equipment_types et ON ei.equipment_type_id = et.equipment_type_id
           LEFT JOIN procurement.vendors pv ON ei.vendor_id = pv.vendor_id
           LEFT JOIN procurement.drone_bay_assignments dba ON ei.equipment_id = dba.equipment_id
               AND dba.unassigned_date IS NULL
           LEFT JOIN procurement.drone_bays db ON dba.bay_id = db.bay_id
           LEFT JOIN fleet.vehicle_equipment ve ON ve.serial_number = ei.serial_number
           LEFT JOIN fleet.vehicles fl ON ve.vehicle_id = fl.vehicle_id
           ORDER BY et.type_name, ei.equipment_name""",
        (),
    )
    return render_template("equipment.html", equipment=equipment or [])


@app.route("/equipment/<equipment_id>")
@login_required
def equipment_detail(equipment_id):
    """View equipment details with vendor, assignment, and specs"""
    equipment = fetch_one(
        """SELECT ei.*, et.type_name,
                  pv.vendor_id, pv.vendor_name, pv.phone AS vendor_phone,
                  pv.email AS vendor_email, pv.website AS vendor_website
           FROM procurement.equipment_inventory ei
           JOIN procurement.equipment_types et ON ei.equipment_type_id = et.equipment_type_id
           LEFT JOIN procurement.vendors pv ON ei.vendor_id = pv.vendor_id
           WHERE ei.equipment_id = %s""",
        (equipment_id,),
    )

    if not equipment:
        flash("Equipment not found.", "danger")
        return redirect(url_for("equipment_list"))

    capabilities = fetch_all(
        """SELECT ec.*, c.certification_name
           FROM procurement.equipment_capabilities ec
           LEFT JOIN procurement.certifications c ON ec.certification_required_id = c.certification_id
           WHERE ec.equipment_id = %s""",
        (equipment_id,),
    )

    maintenance = fetch_all(
        """SELECT em.*, pv.vendor_name
           FROM procurement.equipment_maintenance em
           LEFT JOIN procurement.vendors pv ON em.vendor_id = pv.vendor_id
           WHERE em.equipment_id = %s ORDER BY em.maintenance_date DESC LIMIT 20""",
        (equipment_id,),
    )

    bay_assignment = fetch_one(
        """SELECT dba.*, db.bay_name, db.location_description
           FROM procurement.drone_bay_assignments dba
           JOIN procurement.drone_bays db ON dba.bay_id = db.bay_id
           WHERE dba.equipment_id = %s AND dba.unassigned_date IS NULL""",
        (equipment_id,),
    )

    vehicle_assignment = fetch_one(
        """SELECT ve.*, fl.unit_number, fl.year, fl.make, fl.model, fl.license_plate, fl.vehicle_id
           FROM fleet.vehicle_equipment ve
           JOIN fleet.vehicles fl ON ve.vehicle_id = fl.vehicle_id
           WHERE ve.serial_number = %s""",
        (equipment["serial_number"],),
    ) if equipment.get("serial_number") else None

    return render_template("equipment_detail.html", equipment=equipment,
                         capabilities=capabilities or [], maintenance=maintenance or [],
                         bay_assignment=bay_assignment, vehicle_assignment=vehicle_assignment)


# DRONE BAYS & DISPATCH
@app.route("/drone-bays")
@login_required
def drone_bays():
    """View all drone bays and capacity"""
    bays_data = fetch_all(
        """SELECT 
            db.bay_id,
            db.bay_name,
            db.location_description,
            db.capacity_light_drones,
            db.capacity_agricultural_drones,
            COALESCE(COUNT(CASE WHEN et.type_name LIKE '%Light%' THEN 1 END), 0) AS light_assigned,
            COALESCE(COUNT(CASE WHEN et.type_name LIKE '%Agricultural%' THEN 1 END), 0) AS ag_assigned,
            (db.capacity_light_drones - COALESCE(COUNT(CASE WHEN et.type_name LIKE '%Light%' THEN 1 END), 0)) AS light_available,
            (db.capacity_agricultural_drones - COALESCE(COUNT(CASE WHEN et.type_name LIKE '%Agricultural%' THEN 1 END), 0)) AS ag_available
        FROM procurement.drone_bays db
        LEFT JOIN procurement.drone_bay_assignments dba ON db.bay_id = dba.bay_id 
            AND dba.unassigned_date IS NULL
        LEFT JOIN procurement.equipment_inventory ei ON dba.equipment_id = ei.equipment_id
        LEFT JOIN procurement.equipment_types et ON ei.equipment_type_id = et.equipment_type_id
        GROUP BY db.bay_id, db.bay_name, db.location_description, 
                 db.capacity_light_drones, db.capacity_agricultural_drones
        ORDER BY db.bay_id""",
        (),
    )
    
    return render_template("drone_bays.html", bays=bays_data or [])


@app.route("/dispatch")
@login_required
def dispatch_dashboard():
    """Dispatch operations dashboard"""
    available_drones = fetch_all(
        """SELECT 
            ei.equipment_id,
            ei.equipment_name,
            et.type_name,
            ei.model_number,
            db.bay_name,
            ei.status
        FROM procurement.equipment_inventory ei
        JOIN procurement.equipment_types et ON ei.equipment_type_id = et.equipment_type_id
        LEFT JOIN procurement.drone_bay_assignments dba ON ei.equipment_id = dba.equipment_id 
            AND dba.unassigned_date IS NULL
        LEFT JOIN procurement.drone_bays db ON dba.bay_id = db.bay_id
        WHERE et.type_name LIKE 'Drone%' AND ei.status = 'operational'
        ORDER BY db.bay_name, ei.equipment_name""",
        (),
    )
    
    bay_status = fetch_all(
        """SELECT bay_name, capacity_light_drones, capacity_agricultural_drones,
                  COALESCE(COUNT(*), 0) as assigned
           FROM procurement.drone_bays db
           LEFT JOIN procurement.drone_bay_assignments dba ON db.bay_id = dba.bay_id
           GROUP BY db.bay_id, db.bay_name, db.capacity_light_drones, db.capacity_agricultural_drones""",
        (),
    )
    
    return render_template("dispatch.html", drones=available_drones or [], 
                         bay_status=bay_status or [])


# CERTIFICATIONS
@app.route("/certifications")
@login_required
def certifications_list():
    """List all available certifications"""
    certs = fetch_all(
        """SELECT * FROM procurement.certifications
           ORDER BY certification_name""",
        (),
    )
    return render_template("certifications.html", certifications=certs or [])


@app.route("/certification/<cert_id>")
@login_required
def certification_detail(cert_id):
    """View certification details"""
    cert = fetch_one(
        "SELECT * FROM procurement.certifications WHERE certification_id = %s",
        (cert_id,),
    )
    
    if not cert:
        flash("Certification not found.", "danger")
        return redirect(url_for("certifications_list"))
    
    providers = fetch_all(
        """SELECT vc.*, v.vendor_name
           FROM procurement.vendor_certifications vc
           JOIN procurement.vendors v ON vc.vendor_id = v.vendor_id
           WHERE vc.certification_id = %s AND vc.is_active = TRUE""",
        (cert_id,),
    )
    
    return render_template("certification_detail.html", certification=cert,
                         providers=providers or [])


# ADMIN CONFIGURATION
@app.route("/admin/vendors")
@login_required
def admin_vendors():
    """Admin: Manage vendors"""
    categories = fetch_all(
        "SELECT * FROM procurement.vendor_categories ORDER BY category_name",
        (),
    )
    
    vendors = fetch_all(
        """SELECT v.*, vc.category_name
           FROM procurement.vendors v
           JOIN procurement.vendor_categories vc ON v.category_id = vc.category_id
           ORDER BY v.vendor_name""",
        (),
    )
    
    return render_template("admin_vendors.html", vendors=vendors or [], 
                         categories=categories or [])


@app.route("/admin/certifications")
@login_required
def admin_certifications():
    """Admin: Manage certifications"""
    certs = fetch_all(
        """SELECT * FROM procurement.certifications
           ORDER BY certification_name""",
        (),
    )
    return render_template("admin_certifications.html", certifications=certs or [])


@app.route("/admin/equipment")
@login_required
def admin_equipment():
    """Admin: Manage equipment"""
    equipment_types = fetch_all(
        "SELECT * FROM procurement.equipment_types ORDER BY type_name",
        (),
    )
    
    equipment = fetch_all(
        """SELECT ei.*, et.type_name, v.vendor_name
           FROM procurement.equipment_inventory ei
           JOIN procurement.equipment_types et ON ei.equipment_type_id = et.equipment_type_id
           LEFT JOIN procurement.vendors v ON ei.vendor_id = v.vendor_id
           ORDER BY et.type_name, ei.equipment_name""",
        (),
    )
    
    return render_template("admin_equipment.html", equipment=equipment or [],
                         equipment_types=equipment_types or [])


@app.route("/admin/drone-bays")
@login_required
def admin_drone_bays():
    """Admin: Manage drone bays"""
    bays = fetch_all(
        "SELECT * FROM procurement.drone_bays ORDER BY bay_id",
        (),
    )
    
    bays_with_drones = []
    for bay in bays:
        drones = fetch_all(
            """SELECT ei.equipment_id, ei.equipment_name, et.type_name
               FROM procurement.drone_bay_assignments dba
               JOIN procurement.equipment_inventory ei ON dba.equipment_id = ei.equipment_id
               JOIN procurement.equipment_types et ON ei.equipment_type_id = et.equipment_type_id
               WHERE dba.bay_id = %s AND dba.unassigned_date IS NULL""",
            (bay["bay_id"],),
        )
        bay["assigned_drones"] = drones or []
    
    return render_template("admin_drone_bays.html", bays=bays or [])


# ============================================================================
# MODULE HR: LICENSING & CERTIFICATIONS
# ============================================================================

@app.route("/hr/qualifications")
@login_required
def hr_qualifications():
    """List all available qualification types from catalog"""
    quals = fetch_all(
        "SELECT * FROM workforce.qualification_catalog ORDER BY qualification_type, qualification_name",
        ()
    )
    return render_template("hr_qualifications.html", qualifications=quals or [])


@app.route("/hr/positions")
@login_required
def hr_positions():
    """List all job positions with requirements"""
    positions = fetch_all(
        """SELECT jp.*, sl.service_line_name
           FROM workforce.job_positions jp
           LEFT JOIN workforce.service_lines sl ON jp.service_line_id = sl.service_line_id
           ORDER BY jp.position_name""",
        (),
    )
    for pos in positions:
        pos["requirements"] = fetch_all(
            """SELECT pqr.is_mandatory,
                      qc.qualification_name, qc.qualification_code, qc.qualification_type
               FROM workforce.position_qualification_requirements pqr
               JOIN workforce.qualification_catalog qc ON pqr.qualification_id = qc.qualification_id
               WHERE pqr.position_id = %s""",
            (pos["position_id"],),
        ) or []
    return render_template("hr_positions.html", positions=positions or [])


@app.route("/hr/employees")
@login_required
def hr_employees():
    """HR view of employees with qualification status"""
    # Check permission
    if "hr.view_all_employees" not in session.get("permissions", []):
        flash("You don't have permission to access HR functions.", "danger")
        return redirect(url_for("dashboard"))
    
    employees = fetch_all(
        """SELECT e.employee_id,
                  p.first_name, p.last_name,
                  e.job_title,
                  COUNT(DISTINCT q.employee_qualification_id) AS qual_count,
                  COUNT(DISTINCT CASE WHEN q.status = 'expired' THEN q.employee_qualification_id END) AS expired_count
           FROM hvo.employees e
           JOIN hvo.people p ON e.person_id = p.person_id
           LEFT JOIN workforce.vw_employee_qualification_status q ON e.employee_id = q.employee_id
           GROUP BY e.employee_id, p.first_name, p.last_name, e.job_title
           ORDER BY p.last_name, p.first_name""",
        (),
    )
    return render_template("hr_employees.html", employees=employees or [])


@app.route("/hr/employees/<employee_id>")
@login_required
def hr_employee_detail(employee_id):
    """HR view of single employee qualifications"""
    # Check permission
    if "hr.view_all_employees" not in session.get("permissions", []) and "employee.view_profile" not in session.get("permissions", []):
        flash("You don't have permission to view employee details.", "danger")
        return redirect(url_for("dashboard"))
    
    employee = fetch_one(
        """SELECT e.*, p.first_name, p.last_name, p.email, p.phone
           FROM hvo.employees e
           JOIN hvo.people p ON e.person_id = p.person_id
           WHERE e.employee_id = %s""",
        (employee_id,),
    )
    if not employee:
        flash("Employee not found.", "danger")
        return redirect(url_for("hr_employees"))

    qualifications = fetch_all(
        """SELECT * FROM workforce.vw_employee_qualification_status
           WHERE employee_id = %s
           ORDER BY expiration_date""",
        (employee_id,),
    )

    training_records = fetch_all(
        """SELECT tr.*, tc.course_name, tc.course_code
           FROM workforce.employee_training_records tr
           JOIN workforce.training_courses tc ON tr.training_course_id = tc.training_course_id
           WHERE tr.employee_id = %s
           ORDER BY tr.completed_at DESC""",
        (employee_id,),
    )

    available_quals = fetch_all(
        "SELECT qualification_id, qualification_name, qualification_code, qualification_type FROM workforce.qualification_catalog ORDER BY qualification_name",
        ()
    )

    today = datetime.now().date()
    return render_template("hr_employee_detail.html",
                         employee=employee,
                         qualifications=qualifications or [],
                         training_records=training_records or [],
                         available_quals=available_quals or [],
                         today=today)


@app.route("/hr/employees/<employee_id>/add-qualification", methods=["POST"])
@login_required
def hr_add_qualification(employee_id):
    """Add a qualification (license or certification) to an employee"""
    qualification_id = request.form.get("qualification_id")
    credential_number = request.form.get("credential_number")
    issue_date = request.form.get("issue_date") or None
    expiration_date = request.form.get("expiration_date")
    notes = request.form.get("notes")

    if not all([qualification_id, expiration_date]):
        flash("Qualification and expiration date are required.", "danger")
        return redirect(url_for("hr_employee_detail", employee_id=employee_id))

    try:
        execute(
            """INSERT INTO workforce.employee_qualifications
               (employee_id, qualification_id, credential_number, issue_date, expiration_date, notes)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (employee_id, qualification_id, credential_number, issue_date, expiration_date, notes),
        )
        flash("Qualification added successfully.", "success")
    except Exception as e:
        flash(f"Error adding qualification: {str(e)}", "danger")

    return redirect(url_for("hr_employee_detail", employee_id=employee_id))


@app.route("/hr/employees/<employee_id>/update-addresses", methods=["POST"])
@login_required
def hr_update_employee_addresses(employee_id):
    """Update employee mailing and shipping addresses - Director of Operations only"""
    # Simple approach: Check if current user is Director by matching their display_name 
    # with a Director employee (since display_name = first_name for our users)
    user_display_name = session.get("display_name", "")
    
    # Get the current user's job title by looking up employees with matching name
    current_user_job_title = fetch_one(
        """SELECT e.job_title FROM hvo.employees e
           JOIN hvo.people p ON e.person_id = p.person_id
           WHERE p.first_name = %s OR CONCAT(p.first_name, ' ', p.last_name) = %s
           LIMIT 1""",
        (user_display_name, user_display_name),
    )
    
    if not current_user_job_title or "Director" not in (current_user_job_title.get("job_title") or ""):
        flash("Only Directors of Operations can edit employee addresses.", "danger")
        return redirect(url_for("hr_employee_detail", employee_id=employee_id))
    
    mailing_address = request.form.get("mailing_address", "").strip()
    shipping_address = request.form.get("shipping_address", "").strip()
    
    try:
        execute(
            """UPDATE hvo.employees 
               SET mailing_address = %s, shipping_address = %s
               WHERE employee_id = %s""",
            (mailing_address or None, shipping_address or None, employee_id),
        )
        flash("Employee addresses updated successfully.", "success")
    except Exception as e:
        flash(f"Error updating addresses: {str(e)}", "danger")
    
    return redirect(url_for("hr_employee_detail", employee_id=employee_id))


@app.route("/hr/compliance")
@login_required
def hr_compliance():
    """HR compliance dashboard - expiring credentials"""
    expiring = fetch_all(
        """SELECT * FROM workforce.vw_employee_expiration_queue
           WHERE expiration_date <= CURRENT_DATE + INTERVAL '90 days'
           ORDER BY expiration_date""",
        (),
    )
    return render_template("hr_compliance.html", expiring=expiring or [])


# ============================================================================
# EMPLOYEE SELF-SERVICE PORTAL
# ============================================================================

@app.route("/portal")
@login_required
def employee_portal():
    """Employee self-service portal dashboard"""
    user_id = session["user_id"]
    
    # Get employee info from portal user
    user = fetch_one(
        "SELECT * FROM atlas_app.app_users WHERE app_user_id = %s",
        (user_id,),
    )
    
    # Get current shift status
    shift_status = fetch_one(
        """SELECT * FROM hr.vw_employee_current_shift 
           WHERE employee_id IN (SELECT employee_id FROM hr.employees WHERE user_id = %s)
           LIMIT 1""",
        (user_id,),
    )
    
    # Get today's hours worked
    today_hours = fetch_one(
        """SELECT COALESCE(SUM(regular_hours + COALESCE(overtime_hours, 0)), 0) as hours_worked
           FROM hr.employee_time_entries
           WHERE employee_id IN (SELECT employee_id FROM hr.employees WHERE user_id = %s)
             AND DATE(clock_in_at) = CURRENT_DATE""",
        (user_id,),
    )
    
    # Get certification alerts
    alerts = fetch_all(
        """SELECT * FROM hr.vw_expiring_certifications
           WHERE employee_id IN (SELECT employee_id FROM hr.employees WHERE user_id = %s)
             AND days_remaining <= 30
           ORDER BY days_remaining ASC
           LIMIT 10""",
        (user_id,),
    )
    
    # Get current earnings for open pay period
    earnings = fetch_one(
        """SELECT * FROM hr.employee_earnings
           WHERE employee_id IN (SELECT employee_id FROM hr.employees WHERE user_id = %s)
             AND pay_status = 'pending'
           ORDER BY pay_period_end DESC
           LIMIT 1""",
        (user_id,),
    )
    
    return render_template("employee_portal.html", 
                         user=user,
                         shift_status=shift_status,
                         today_hours=today_hours,
                         alerts=alerts or [],
                         earnings=earnings)


@app.route("/portal/clock", methods=["GET", "POST"])
@login_required
def employee_clock():
    """Employee clock in/out"""
    user_id = session["user_id"]
    
    if request.method == "POST":
        action = request.form.get("action")
        if action not in {"clock_in", "clock_out"}:
            flash("Unknown clock action.", "danger")
        else:
            try:
                employee = fetch_one(
                    "SELECT employee_id FROM hr.employees WHERE user_id = %s",
                    (user_id,),
                )
                if employee:
                    if action == "clock_in":
                        execute(
                            """INSERT INTO hr.employee_time_entries(employee_id, clock_in_at, clock_in_method)
                               VALUES (%s, clock_timestamp(), 'web')""",
                            (employee["employee_id"],),
                        )
                        flash("Clocked in successfully.", "success")
                    else:  # clock_out
                        execute(
                            """UPDATE hr.employee_time_entries SET clock_out_at = clock_timestamp(), clock_out_method = 'web'
                               WHERE employee_id = %s AND clock_out_at IS NULL""",
                            (employee["employee_id"],),
                        )
                        flash("Clocked out successfully.", "success")
                else:
                    flash("Employee record not found.", "danger")
            except Exception as e:
                flash(f"Error: {str(e)}", "danger")
            
            return redirect(url_for("employee_clock"))
    
    # Get clock history
    employee = fetch_one(
        "SELECT employee_id FROM hr.employees WHERE user_id = %s",
        (user_id,),
    )
    
    clock_history = []
    if employee:
        clock_history = fetch_all(
            """SELECT clock_in_at, clock_out_at,
                      (regular_hours + COALESCE(overtime_hours, 0)) as hours_worked
               FROM hr.employee_time_entries
               WHERE employee_id = %s
               ORDER BY clock_in_at DESC
               LIMIT 20""",
            (employee["employee_id"],),
        )
    
    return render_template("employee_clock.html", 
                         clock_history=clock_history or [],
                         shift_status=None)


@app.route("/portal/earnings")
@login_required
def employee_earnings():
    """View employee earnings and pay history"""
    user_id = session["user_id"]
    
    employee = fetch_one(
        "SELECT employee_id, employee_number, first_name, last_name, hourly_rate FROM hr.employees WHERE user_id = %s",
        (user_id,),
    )
    
    if not employee:
        flash("Employee record not found.", "danger")
        return redirect(url_for("employee_portal"))
    
    # Get earnings history
    earnings_history = fetch_all(
        """SELECT earnings_id, pay_period_start, pay_period_end, regular_hours, overtime_hours,
                  gross_pay, net_pay, pay_status, created_at
           FROM hr.employee_earnings
           WHERE employee_id = %s
           ORDER BY pay_period_end DESC
           LIMIT 24""",
        (employee["employee_id"],),
    )
    
    # Get deductions for current/last pay period
    current_earnings = fetch_one(
        """SELECT earnings_id FROM hr.employee_earnings
           WHERE employee_id = %s AND pay_status = 'pending'
           ORDER BY pay_period_end DESC LIMIT 1""",
        (employee["employee_id"],),
    )
    
    deductions = []
    if current_earnings:
        deductions = fetch_all(
            """SELECT deduction_type, description, amount FROM hr.employee_deductions
               WHERE earnings_id = %s""",
            (current_earnings["earnings_id"],),
        )
    
    return render_template("employee_earnings.html",
                         employee=employee,
                         earnings_history=earnings_history or [],
                         deductions=deductions or [])


@app.route("/portal/certifications")
@login_required
def employee_certifications():
    """View employee qualifications and certifications with expiration alerts"""
    user_id = session["user_id"]
    
    employee = fetch_one(
        "SELECT employee_id, employee_number, first_name, last_name FROM hr.employees WHERE user_id = %s",
        (user_id,),
    )
    
    if not employee:
        flash("Employee record not found.", "danger")
        return redirect(url_for("employee_portal"))
    
    # Get all certifications
    certifications = fetch_all(
        """SELECT * FROM hr.vw_expiring_certifications
           WHERE employee_id = %s
           ORDER BY CASE alert_level
                      WHEN 'CRITICAL' THEN 1
                      WHEN 'WARNING' THEN 2
                      ELSE 3
                    END,
                    days_remaining ASC""",
        (employee["employee_id"],),
    )
    
    # Count alerts
    critical_count = sum(1 for c in (certifications or []) if c.get("alert_level") == "CRITICAL")
    warning_count = sum(1 for c in (certifications or []) if c.get("alert_level") == "WARNING")
    
    return render_template("employee_certifications.html",
                         employee=employee,
                         certifications=certifications or [],
                         critical_count=critical_count,
                         warning_count=warning_count)


# ============================================================================
# MESSAGING SYSTEM ROUTES
# ============================================================================

@app.route("/messages")
@login_required
def messages_inbox():
    """Display user's message inbox"""
    user_id = session.get("user_id")
    
    # Get all conversations for current user
    conversations = fetch_all("""
        SELECT 
            mc.conversation_id,
            mc.conversation_name,
            mc.is_direct_message,
            mc.created_at,
            mc.updated_at,
            COUNT(DISTINCT m.message_id) as message_count,
            MAX(m.created_at) as last_message_at,
            MAX(m.sender_id) as last_sender_id,
            STRING_AGG(DISTINCT au.display_name, ', ') as participant_names
        FROM hvo.messages_conversations mc
        LEFT JOIN hvo.conversation_participants cp ON mc.conversation_id = cp.conversation_id
        LEFT JOIN hvo.messages m ON mc.conversation_id = m.conversation_id
        LEFT JOIN atlas_app.app_users au ON cp.app_user_id = au.app_user_id AND au.app_user_id != %s
        WHERE cp.app_user_id = %s
        GROUP BY mc.conversation_id, mc.conversation_name, mc.is_direct_message, mc.created_at, mc.updated_at
        ORDER BY mc.updated_at DESC
    """, (user_id, user_id))
    
    # Get all employees for new message dropdown
    employees = fetch_all("""
        SELECT DISTINCT
            au.app_user_id,
            au.display_name,
            hp.first_name,
            hp.last_name
        FROM atlas_app.app_users au
        LEFT JOIN hvo.employees he ON au.app_user_id::text = (
            SELECT app_user_id FROM atlas_app.app_users 
            WHERE display_name LIKE CONCAT(hp.first_name, '%')
        )
        LEFT JOIN hvo.people hp ON he.person_id = hp.person_id
        WHERE au.active = true AND au.app_user_id != %s
        ORDER BY au.display_name
    """, (user_id,))
    
    # If no employees found, get all users
    if not employees:
        employees = fetch_all("""
            SELECT 
                app_user_id,
                display_name,
                NULL as first_name,
                NULL as last_name
            FROM atlas_app.app_users
            WHERE active = true AND app_user_id != %s
            ORDER BY display_name
        """, (user_id,))
    
    return render_template("messages_inbox.html", 
                         conversations=conversations or [],
                         employees=employees or [])


@app.route("/messages/conversation/<conversation_id>")
@login_required
def view_conversation(conversation_id):
    """Display conversation messages"""
    user_id = session.get("user_id")
    
    # Verify user is part of conversation
    is_participant = fetch_one("""
        SELECT 1 FROM hvo.conversation_participants
        WHERE conversation_id = %s AND app_user_id = %s
    """, (conversation_id, user_id))
    
    if not is_participant:
        flash("You don't have access to this conversation", "error")
        return redirect(url_for("messages_inbox"))
    
    # Get conversation info
    conv_info = fetch_one("""
        SELECT 
            mc.conversation_id,
            mc.conversation_name,
            mc.is_direct_message,
            STRING_AGG(DISTINCT au.display_name, ', ') as participants
        FROM hvo.messages_conversations mc
        LEFT JOIN hvo.conversation_participants cp ON mc.conversation_id = cp.conversation_id
        LEFT JOIN atlas_app.app_users au ON cp.app_user_id = au.app_user_id
        WHERE mc.conversation_id = %s
        GROUP BY mc.conversation_id, mc.conversation_name, mc.is_direct_message
    """, (conversation_id,))
    
    # Get all messages
    messages = fetch_all("""
        SELECT 
            m.message_id,
            m.conversation_id,
            m.sender_id,
            au.display_name as sender_name,
            m.message_text,
            m.created_at,
            m.is_edited,
            m.updated_at
        FROM hvo.messages m
        JOIN atlas_app.app_users au ON m.sender_id = au.app_user_id
        WHERE m.conversation_id = %s
        ORDER BY m.created_at ASC
    """, (conversation_id,))
    
    # Mark messages as read
    execute("""
        INSERT INTO hvo.message_read_receipts (message_id, reader_id)
        SELECT DISTINCT m.message_id, %s
        FROM hvo.messages m
        WHERE m.conversation_id = %s AND m.sender_id != %s
        ON CONFLICT (message_id, reader_id) DO NOTHING
    """, (user_id, conversation_id, user_id))
    
    return render_template("conversation.html",
                         conversation=conv_info,
                         messages=messages or [])


@app.route("/messages/send", methods=["POST"])
@login_required
def send_message():
    """Send a message to a conversation"""
    user_id = session.get("user_id")
    conversation_id = request.form.get("conversation_id")
    message_text = request.form.get("message_text", "").strip()
    
    if not message_text:
        flash("Message cannot be empty", "error")
        return redirect(request.referrer or url_for("messages_inbox"))
    
    # Verify user is part of conversation
    is_participant = fetch_one("""
        SELECT 1 FROM hvo.conversation_participants
        WHERE conversation_id = %s AND app_user_id = %s
    """, (conversation_id, user_id))
    
    if not is_participant:
        flash("You don't have access to this conversation", "error")
        return redirect(url_for("messages_inbox"))
    
    # Save message
    execute("""
        INSERT INTO hvo.messages (conversation_id, sender_id, message_text)
        VALUES (%s, %s, %s)
    """, (conversation_id, user_id, message_text))
    
    # Update conversation timestamp
    execute("""
        UPDATE hvo.messages_conversations
        SET updated_at = clock_timestamp()
        WHERE conversation_id = %s
    """, (conversation_id,))
    
    flash("Message sent!", "success")
    return redirect(url_for("view_conversation", conversation_id=conversation_id))


@app.route("/messages/start/<recipient_id>")
@login_required
def start_direct_message(recipient_id):
    """Start or retrieve direct message conversation with a user"""
    user_id = session.get("user_id")
    
    # Check if direct message conversation already exists
    existing_conv = fetch_one("""
        SELECT mc.conversation_id
        FROM hvo.messages_conversations mc
        WHERE mc.is_direct_message = true
        AND EXISTS (
            SELECT 1 FROM hvo.conversation_participants cp1
            WHERE cp1.conversation_id = mc.conversation_id
            AND cp1.app_user_id = %s
        )
        AND EXISTS (
            SELECT 1 FROM hvo.conversation_participants cp2
            WHERE cp2.conversation_id = mc.conversation_id
            AND cp2.app_user_id = %s
        )
        LIMIT 1
    """, (user_id, recipient_id))
    
    if existing_conv:
        return redirect(url_for("view_conversation", 
                              conversation_id=existing_conv["conversation_id"]))
    
    # Create new direct message conversation
    conv_id = None
    try:
        # Get recipient name for conversation name
        recipient = fetch_one("""
            SELECT display_name FROM atlas_app.app_users
            WHERE app_user_id = %s
        """, (recipient_id,))
        
        # Insert conversation
        conv = execute_fetch_one("""
            INSERT INTO hvo.messages_conversations 
            (is_direct_message, conversation_name, created_by)
            VALUES (true, %s, %s)
            RETURNING conversation_id
        """, (f"DM: {recipient['display_name']}", user_id))
        
        conv_id = conv["conversation_id"] if conv else None
        
        if conv_id:
            # Add both participants
            execute("""
                INSERT INTO hvo.conversation_participants (conversation_id, app_user_id)
                VALUES (%s, %s), (%s, %s)
            """, (conv_id, user_id, conv_id, recipient_id))
            
            return redirect(url_for("view_conversation", conversation_id=conv_id))
    
    except Exception as e:
        print(f"Error creating DM: {e}")
        flash("Error starting conversation", "error")
        return redirect(url_for("messages_inbox"))


@app.route("/messages/create-group", methods=["POST"])
@login_required
def create_group_conversation():
    """Create a new group conversation"""
    user_id = session.get("user_id")
    conv_name = request.form.get("conversation_name", "").strip()
    participant_ids = request.form.getlist("participants")
    
    if not conv_name:
        flash("Conversation name is required", "error")
        return redirect(url_for("messages_inbox"))
    
    if not participant_ids:
        flash("Select at least one participant", "error")
        return redirect(url_for("messages_inbox"))
    
    try:
        # Create conversation
        conv = execute_fetch_one("""
            INSERT INTO hvo.messages_conversations 
            (is_direct_message, conversation_name, created_by)
            VALUES (false, %s, %s)
            RETURNING conversation_id
        """, (conv_name, user_id))
        
        if conv:
            conv_id = conv["conversation_id"]
            
            # Add creator as participant
            execute("""
                INSERT INTO hvo.conversation_participants (conversation_id, app_user_id)
                VALUES (%s, %s)
            """, (conv_id, user_id))
            
            # Add selected participants
            for participant_id in participant_ids:
                try:
                    execute("""
                        INSERT INTO hvo.conversation_participants (conversation_id, app_user_id)
                        VALUES (%s, %s)
                    """, (conv_id, participant_id))
                except:
                    pass  # Skip if participant already exists
            
            flash("Group conversation created!", "success")
            return redirect(url_for("view_conversation", conversation_id=conv_id))
    
    except Exception as e:
        print(f"Error creating group: {e}")
        flash("Error creating conversation", "error")
    
    return redirect(url_for("messages_inbox"))


@app.route("/messages/delete/<message_id>", methods=["POST"])
@login_required
def delete_message(message_id):
    """Delete a message (only the sender can delete)"""
    user_id = session.get("user_id")
    
    # Verify ownership
    msg = fetch_one("""
        SELECT sender_id, conversation_id FROM hvo.messages
        WHERE message_id = %s
    """, (message_id,))
    
    if not msg or msg["sender_id"] != user_id:
        flash("You can only delete your own messages", "error")
        return redirect(request.referrer or url_for("messages_inbox"))
    
    conversation_id = msg["conversation_id"]
    
    # Delete message and its read receipts
    execute("DELETE FROM hvo.message_read_receipts WHERE message_id = %s", (message_id,))
    execute("DELETE FROM hvo.messages WHERE message_id = %s", (message_id,))
    
    flash("Message deleted", "success")
    return redirect(url_for("view_conversation", conversation_id=conversation_id))


# ============================================================================
# EQUIPMENT MANAGEMENT - DIRECTOR OF OPERATIONS
# ============================================================================

@app.route("/hvo-equipment")
@login_required
def hvo_equipment_list():
    """View HVO equipment inventory"""
    equipment = fetch_all(
        """SELECT e.equipment_id, e.equipment_name, e.equipment_type, e.serial_number,
                  e.status, e.location, e.purchase_date, e.purchase_cost,
                  COUNT(DISTINCT ea.assignment_id) as assignment_count
           FROM hvo.equipment e
           LEFT JOIN hvo.equipment_assignments ea ON e.equipment_id = ea.equipment_id 
                   AND ea.status = 'Assigned'
           GROUP BY e.equipment_id, e.equipment_name, e.equipment_type, e.serial_number,
                    e.status, e.location, e.purchase_date, e.purchase_cost
           ORDER BY e.equipment_id""",
        (),
    )
    return render_template("equipment_list.html", equipment=equipment or [])


@app.route("/hvo-equipment/<int:equipment_id>")
@login_required
def hvo_equipment_detail(equipment_id):
    """View equipment details and assignment history"""
    equipment = fetch_one(
        """SELECT * FROM hvo.equipment WHERE equipment_id = %s""",
        (equipment_id,),
    )
    
    if not equipment:
        flash("Equipment not found.", "danger")
        return redirect(url_for("hvo_equipment_list"))
    
    assignments = fetch_all(
        """SELECT ea.*, p.first_name, p.last_name, e.employee_id
           FROM hvo.equipment_assignments ea
           JOIN hvo.employees e ON ea.employee_id = e.employee_id
           JOIN hvo.people p ON e.person_id = p.person_id
           WHERE ea.equipment_id = %s
           ORDER BY ea.assigned_date DESC""",
        (equipment_id,),
    )
    
    current_assignment = None
    for assignment in assignments or []:
        if assignment.get("status") == "Assigned" and not assignment.get("return_date"):
            current_assignment = assignment
            break
    
    return render_template("equipment_hvo_detail.html", equipment=equipment,
                         assignments=assignments or [],
                         current_assignment=current_assignment)


@app.route("/hvo-equipment/<int:equipment_id>/assign", methods=["GET", "POST"])
@login_required
@has_permission("admin.manage_equipment")
def hvo_assign_equipment(equipment_id):
    """Director assigns equipment to employee"""
    equipment = fetch_one(
        """SELECT * FROM hvo.equipment WHERE equipment_id = %s""",
        (equipment_id,),
    )
    
    if not equipment:
        flash("Equipment not found.", "danger")
        return redirect(url_for("hvo_equipment_list"))
    
    if request.method == "POST":
        employee_id = request.form.get("employee_id")
        notes = request.form.get("notes", "").strip()
        
        if not employee_id:
            flash("Please select an employee.", "danger")
            return redirect(url_for("hvo_assign_equipment", equipment_id=equipment_id))
        
        try:
            # Return any current assignments for this equipment
            execute(
                """UPDATE hvo.equipment_assignments 
                   SET return_date = CURRENT_TIMESTAMP, status = 'Returned'
                   WHERE equipment_id = %s AND status = 'Assigned' AND return_date IS NULL""",
                (equipment_id,),
            )
            
            # Create new assignment
            execute(
                """INSERT INTO hvo.equipment_assignments 
                   (equipment_id, employee_id, assigned_by, notes)
                   VALUES (%s, %s, (SELECT employee_id FROM hvo.employees e JOIN hvo.people p ON e.person_id = p.person_id WHERE p.first_name = %s LIMIT 1), %s)""",
                (equipment_id, employee_id, session.get("display_name"), notes),
            )
            
            flash(f"Equipment '{equipment['equipment_name']}' assigned successfully.", "success")
            return redirect(url_for("hvo_equipment_detail", equipment_id=equipment_id))
        except Exception as e:
            flash(f"Error assigning equipment: {str(e)}", "danger")
    
    # Get list of employees
    employees = fetch_all(
        """SELECT e.employee_id, p.first_name, p.last_name, e.job_title
           FROM hvo.employees e
           JOIN hvo.people p ON e.person_id = p.person_id
           ORDER BY p.first_name, p.last_name""",
        (),
    )
    
    return render_template("assign_equipment.html", equipment=equipment,
                         employees=employees or [])


@app.route("/hvo-equipment/<int:equipment_id>/return", methods=["POST"])
@login_required
@has_permission("admin.manage_equipment")
def hvo_return_equipment(equipment_id):
    """Director marks equipment as returned"""
    try:
        execute(
            """UPDATE hvo.equipment_assignments 
               SET return_date = CURRENT_TIMESTAMP, status = 'Returned'
               WHERE equipment_id = %s AND status = 'Assigned' AND return_date IS NULL""",
            (equipment_id,),
        )
        
        flash("Equipment marked as returned.", "success")
    except Exception as e:
        flash(f"Error returning equipment: {str(e)}", "danger")
    
    return redirect(url_for("hvo_equipment_detail", equipment_id=equipment_id))


if __name__ == "__main__":
    app.run(
        host=os.getenv("ATLAS_HOST", "127.0.0.1"),
        port=int(os.getenv("ATLAS_PORT", "5000")),
        debug=os.getenv("ATLAS_DEBUG", "false").lower() == "true",
    )
