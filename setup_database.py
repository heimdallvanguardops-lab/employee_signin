#!/usr/bin/env python3
"""
Complete database setup for Project Atlas
Runs all SQL initialization and verification scripts in order
"""

import os
import sys
import subprocess
from pathlib import Path
from dotenv import load_dotenv
import psycopg

# Load environment
load_dotenv(Path(__file__).parent / ".env")

def get_connection():
    """Get database connection"""
    url = os.getenv("ATLAS_DATABASE_URL", "").strip()
    if not url:
        raise RuntimeError("ATLAS_DATABASE_URL not configured in .env")
    return psycopg.connect(url)

def run_sql_file(conn, filepath, description):
    """Run a SQL file"""
    try:
        with open(filepath, 'r') as f:
            sql = f.read()
        
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()
        print(f"✓ {description}")
        return True
    except Exception as e:
        print(f"✗ {description}")
        print(f"  Error: {str(e)}")
        return False


def run_python_script(project_dir: Path, script_name: str, description: str) -> bool:
    """Run a setup script as a separate process so script-level code is isolated."""
    script_path = project_dir / script_name
    if not script_path.exists():
        print(f"⊘ {description} (file not found: {script_name})")
        return True
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(project_dir),
            check=False,
            capture_output=True,
            text=True,
        )
        if result.stdout.strip():
            print(result.stdout.strip())
        if result.returncode != 0:
            print(f"✗ {description}")
            if result.stderr.strip():
                print(result.stderr.strip())
            return False
        print(f"✓ {description}")
        return True
    except Exception as e:
        print(f"✗ {description}")
        print(f"  Error: {str(e)}")
        return False

def main():
    print("\n")
    print("╔════════════════════════════════════════════════════════════════╗")
    print("║        PROJECT ATLAS - DATABASE SETUP                         ║")
    print("║              Complete Initialization                          ║")
    print("╚════════════════════════════════════════════════════════════════╝\n")
    
    project_dir = Path(__file__).parent
    sql_dir = project_dir / "sql"
    
    # SQL files in order
    scripts = [
        ("030_01_procurement_vendor_certifications.sql", "Procurement: Vendor Certifications"),
        ("041_01_atlas_web_portal_foundation.sql", "Web Portal: Foundation"),
        ("041_03_chatgpt_conversations_schema.sql", "ChatGPT: Conversations Schema"),
        ("041_05_licensing_certifications_training.sql", "HR: Licensing & Certifications"),
        ("041_07_sample_data_licensing.sql", "Sample Data: Licensing"),
        ("099_sample_data_vendors_clients_equipment.sql", "Sample Data: Vendors & Equipment"),
    ]

    extra_scripts = [
        ("setup_messaging.py", "Messaging module setup"),
        ("setup_notes.py", "Employee notes setup"),
        ("setup_rbac.py", "Role-based access control setup"),
        ("setup_hvo_document_system.py", "Document system setup"),
        ("setup_equipment_system.py", "HVO equipment module setup"),
        ("setup_employee_portal.py", "Employee portal setup"),
    ]
    
    try:
        conn = get_connection()
        print("✓ Connected to database\n")
        
        passed = 0
        failed = 0
        skipped = 0
        
        for filename, description in scripts:
            filepath = sql_dir / filename
            
            if not filepath.exists():
                print(f"⊘ {description} (file not found: {filename})")
                skipped += 1
                continue
            
            if run_sql_file(conn, filepath, description):
                passed += 1
            else:
                failed += 1

        conn.close()

        print("\nRunning supplemental setup scripts...")
        for script_name, description in extra_scripts:
            if run_python_script(project_dir, script_name, description):
                passed += 1
            else:
                failed += 1
        
        print(f"\n{'─'*60}")
        print(f"Results: {passed} passed, {failed} failed, {skipped} skipped")
        
        if failed == 0:
            print("\n✓ Database setup complete!")
            print("\nNext steps:")
            print("  1. Run: .venv\\Scripts\\flask --app app create-admin")
            print("  2. Run: double-click run_atlas.bat")
            print("  3. Open: http://127.0.0.1:5000")
        else:
            print(f"\n✗ Setup had {failed} error(s). Review above.")
            return 1
    
    except Exception as e:
        print(f"\n✗ Connection error: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
