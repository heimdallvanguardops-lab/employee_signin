PROJECT ATLAS - MODULE 041 WEB PORTAL

1. Copy .env.example to .env and enter your PostgreSQL connection string.
2. Double-click run_atlas.bat once to create the Python environment.
3. In Command Prompt inside this folder, run: .venv\Scripts\python setup_database.py
4. In Command Prompt inside this folder, run: .venv\Scripts\flask --app app create-admin
5. Double-click run_atlas.bat.
6. Open http://127.0.0.1:5000
7. After login, open Admin > System Status to confirm all modules are connected.

Admin tools added:
- Setup Center: /admin/setup-center
- Bootstrap Users: /admin/bootstrap-users
- Route Checklist: /admin/route-checklist
- Local Asset Import: /admin/import-local-assets
- Local Asset Import History: /admin/import-local-assets/history

Railway deployment:
- See RAILWAY_DEPLOYMENT.md
- Runtime health endpoint: /healthz
