#!/usr/bin/env python
"""Add address fields to employees table"""
import os
import sys
import psycopg
from dotenv import load_dotenv

load_dotenv()

db_url = os.getenv("ATLAS_DATABASE_URL")
if not db_url:
    print("ERROR: ATLAS_DATABASE_URL not set")
    sys.exit(1)

try:
    conn = psycopg.connect(db_url)
    cursor = conn.cursor()

    # Check if columns exist
    cursor.execute("""
        SELECT column_name FROM information_schema.columns 
        WHERE table_schema='hvo' AND table_name='employees' 
        AND column_name IN ('mailing_address', 'shipping_address')
    """)
    
    existing = set(row[0] for row in cursor.fetchall())
    print(f"Existing address columns: {existing}")
    
    if 'mailing_address' not in existing:
        print("Adding mailing_address column...")
        cursor.execute("ALTER TABLE hvo.employees ADD COLUMN mailing_address text")
    
    if 'shipping_address' not in existing:
        print("Adding shipping_address column...")
        cursor.execute("ALTER TABLE hvo.employees ADD COLUMN shipping_address text")
    
    conn.commit()
    print("SUCCESS: Address columns added")
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")
    sys.exit(1)
