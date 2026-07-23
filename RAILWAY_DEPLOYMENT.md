# Railway Deployment Checklist for Project Atlas

## 1. Create/Connect Railway Project
1. In Railway, create a new project and connect this repository.
2. Ensure the service root points to Project_Atlas.

## 2. Required Files in Project_Atlas
- `requirements.txt`
- `railway.json`
- `Procfile`
- `.env.example`

This project now includes both `railway.json` and `Procfile` using:
`waitress-serve --host=0.0.0.0 --port=$PORT app:app`

## 3. Set Railway Environment Variables
Add these in Railway service variables:
- `ATLAS_DATABASE_URL` = your PostgreSQL connection string
- `ATLAS_SECRET_KEY` = a long random string
- `ATLAS_HOST` = `0.0.0.0`
- `ATLAS_PORT` = `5000`
- `ATLAS_DEBUG` = `false`

## 4. Deploy
1. Trigger deploy from Railway.
2. Open deployment logs and confirm app starts with waitress.

## 5. Initialize Database
Run one-time initialization from Railway shell (or locally against the Railway DB):
1. `python setup_database.py`
2. `flask --app app create-admin`
3. Optional: `flask --app app import-local-assets`

## 6. Validate Runtime
Open these endpoints:
- `/healthz` (must return JSON status ok)
- `/login`
- `/admin/setup-center`
- `/admin/route-checklist`
- `/admin/import-local-assets`

## 7. Post-Deploy Hardening
1. Rotate default/test passwords after initial validation.
2. Restrict DB network exposure if applicable.
3. Keep `ATLAS_DEBUG=false` in production.
4. Monitor `/admin/setup-center` counts and import manifests.

## 8. Troubleshooting
- Crash on startup: verify `ATLAS_DATABASE_URL` and logs.
- 500 on login: confirm `atlas_app.app_users` exists via `setup_database.py`.
- Missing modules: run setup center bootstrap again.
