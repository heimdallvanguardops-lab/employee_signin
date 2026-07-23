#!/usr/bin/env python3
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path.cwd() / '.env')
from db import fetch_all

# Check hr.employees
cols = fetch_all('''SELECT column_name, data_type FROM information_schema.columns 
WHERE table_schema = 'hr' AND table_name = 'employees' 
ORDER BY ordinal_position''')

print('hr.employees columns:')
for c in cols:
    print(f"  {c['column_name']}: {c['data_type']}")

# Check hvo.employees  
print('\nhvo.employees columns:')
cols2 = fetch_all('''SELECT column_name, data_type FROM information_schema.columns 
WHERE table_schema = 'hvo' AND table_name = 'employees' 
ORDER BY ordinal_position''')
for c in cols2:
    print(f"  {c['column_name']}: {c['data_type']}")
