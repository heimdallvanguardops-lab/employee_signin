#!/usr/bin/env python3
"""Check for employee notes table"""

from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path.cwd() / '.env')
from db import fetch_all

# Check if employee_notes table exists
notes = fetch_all('''SELECT * FROM information_schema.tables WHERE table_schema = 'hvo' AND table_name = 'employee_notes' ''')
print('Employee notes table exists:', len(notes) > 0)

# Check what tables exist in hvo schema
tables = fetch_all('''SELECT table_name FROM information_schema.tables WHERE table_schema = 'hvo' ORDER BY table_name''')
print('\nAvailable tables in hvo schema:')
for t in tables:
    print(f"  - {t['table_name']}")
