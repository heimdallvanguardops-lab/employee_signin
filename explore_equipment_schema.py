import os
from dotenv import load_dotenv
import psycopg

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

# Find all tables in hvo schema
cur.execute("""
    SELECT table_name 
    FROM information_schema.tables 
    WHERE table_schema = 'hvo'
    ORDER BY table_name
""")
print("Tables in 'hvo' schema:")
for row in cur.fetchall():
    print(f"  - {row[0]}")

# Check if equipment or asset tables exist
cur.execute("""
    SELECT table_name 
    FROM information_schema.tables 
    WHERE table_schema = 'hvo' 
    AND (table_name ILIKE '%equipment%' OR table_name ILIKE '%asset%')
""")
equipment_tables = cur.fetchall()
print(f"\nEquipment/Asset related tables: {equipment_tables}")

# Try to find equipment table and show its structure
if equipment_tables:
    for table in equipment_tables:
        table_name = table[0]
        print(f"\n--- {table_name} Schema ---")
        cur.execute(f"""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'hvo' AND table_name = %s
            ORDER BY ordinal_position
        """, (table_name,))
        for col in cur.fetchall():
            nullable = "NULL" if col[2] == 'YES' else "NOT NULL"
            print(f"  {col[0]}: {col[1]} ({nullable})")
else:
    print("\nNo equipment tables found. Checking all hvo tables for sample data:")
    cur.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'hvo'
        LIMIT 10
    """)
    for table in cur.fetchall():
        print(f"  {table[0]}")

cur.close()
conn.close()
