#!/usr/bin/env python3
"""Check for time, payroll, and certification tables"""

from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path.cwd() / '.env')
from db import fetch_all

tables = fetch_all('''SELECT table_schema, table_name FROM information_schema.tables 
WHERE (table_name LIKE 'certif%%' OR table_name LIKE 'qual%%' OR table_name LIKE 'license%%' 
       OR table_name LIKE '%%time%%' OR table_name LIKE '%%pay%%' OR table_name LIKE 'earn%%')
ORDER BY table_schema, table_name''')

print('Available tables for certifications/time/payroll:')
for t in tables:
    print(f"  {t['table_schema']}.{t['table_name']}")

# Also check employee_time_entries structure
print('\nemployee_time_entries columns:')
cols = fetch_all('''SELECT column_name, data_type FROM information_schema.columns 
                    WHERE table_schema = 'hvo' AND table_name = 'employee_time_entries' 
                    ORDER BY ordinal_position''')
for col in cols:
    print(f"  - {col['column_name']}: {col['data_type']}")
