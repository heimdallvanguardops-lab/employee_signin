#!/usr/bin/env python3
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path.cwd() / '.env')
from db import fetch_all

# Check employee_clock_status
cols = fetch_all('''SELECT column_name, data_type FROM information_schema.columns 
WHERE table_schema = 'hr' AND table_name = 'employee_clock_status' 
ORDER BY ordinal_position''')

print('hr.employee_clock_status columns:')
for c in cols:
    print(f"  {c['column_name']}: {c['data_type']}")

# Also check hvo version
cols2 = fetch_all('''SELECT column_name, data_type FROM information_schema.columns 
WHERE table_schema = 'hvo' AND table_name = 'employee_clock_status' 
ORDER BY ordinal_position''')

print('\nhvo.employee_clock_status columns:')
for c in cols2:
    print(f"  {c['column_name']}: {c['data_type']}")
