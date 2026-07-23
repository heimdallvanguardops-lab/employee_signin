#!/usr/bin/env python3
import os
from dotenv import load_dotenv
import psycopg

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

# Get column names from hvo.employees
cur.execute("""
SELECT column_name FROM information_schema.columns 
WHERE table_schema='hvo' AND table_name='employees'
ORDER BY ordinal_position
""")

print("Columns in hvo.employees:")
for row in cur.fetchall():
    print(f"  - {row[0]}")

cur.close()
conn.close()
