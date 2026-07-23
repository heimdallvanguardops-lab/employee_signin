import os
from dotenv import load_dotenv
import psycopg

load_dotenv()
try:
    conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
    cur = conn.cursor()
    
    # Check if equipment table exists
    cur.execute("""
        SELECT EXISTS (
            SELECT 1 FROM information_schema.tables 
            WHERE table_schema = 'hvo' AND table_name = 'equipment'
        )
    """)
    exists = cur.fetchone()[0]
    if exists:
        print("✓ Equipment table exists")
        cur.execute("SELECT COUNT(*) FROM hvo.equipment")
        count = cur.fetchone()[0]
        print(f"✓ Equipment records: {count}")
    else:
        print("✗ Equipment table not found")
    
    cur.close()
    conn.close()
except Exception as e:
    print(f"Error: {e}")
