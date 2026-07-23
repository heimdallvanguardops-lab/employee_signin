#!/usr/bin/env python3
"""List all tables in database"""

from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path.cwd() / '.env')
from db import fetch_all

# Get all tables
tables = fetch_all('''SELECT table_schema, table_name FROM information_schema.tables 
WHERE table_schema NOT IN ('pg_catalog', 'information_schema', 'pg_internal')
ORDER BY table_schema, table_name''')

schemas = {}
for t in tables:
    schema = t['table_schema']
    tname = t['table_name']
    if schema not in schemas:
        schemas[schema] = []
    schemas[schema].append(tname)

for schema in sorted(schemas.keys()):
    print(f'\n{schema}:')
    for tname in sorted(schemas[schema]):
        print(f'  - {tname}')
