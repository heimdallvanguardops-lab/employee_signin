@echo off
setlocal
cd /d %~dp0

if not exist .venv (
  py -m venv .venv
)

call .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python setup_database.py

echo.
echo Database bootstrap finished.
echo Next: create admin user with:
echo   .venv\Scripts\flask --app app create-admin
echo Then run run_atlas.bat to start the website.
pause
