#!/usr/bin/env python3
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path.cwd() / '.env')
from db import fetch_all

# Check hr.employee_time_entries
cols = fetch_all('''SELECT column_name, data_type FROM information_schema.columns 
WHERE table_schema = 'hr' AND table_name = 'employee_time_entries' 
ORDER BY ordinal_position''')

print('hr.employee_time_entries columns:')
for c in cols:
    print(f"  {c['column_name']}: {c['data_type']}")
