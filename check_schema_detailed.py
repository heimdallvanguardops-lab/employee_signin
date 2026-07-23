import os
from dotenv import load_dotenv
import psycopg

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

# Check app_users table structure in detail
print("=== APP_USERS TABLE ===")
print("\nColumns:")
cur.execute("""
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema='atlas_app' AND table_name='app_users'
ORDER BY ordinal_position
""")
for col in cur.fetchall():
    nullable = "YES" if col[2] == "YES" else "NO"
    print(f"  {col[0]}: {col[1]} (nullable: {nullable})")

print("\n\nSample data from app_users:")
cur.execute("SELECT app_user_id, username, display_name FROM atlas_app.app_users LIMIT 3")
for row in cur.fetchall():
    print(f"  {row}")

print("\n\n=== EMPLOYEES TABLE ===")
print("\nColumns with 'person' or 'user':")
cur.execute("""
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_schema='hvo' AND table_name='employees'
AND (column_name LIKE '%person%' OR column_name LIKE '%user%')
ORDER BY ordinal_position
""")
for col in cur.fetchall():
    print(f"  {col[0]}: {col[1]}")

print("\n\nForeign key constraints:")
cur.execute("""
SELECT constraint_name, column_name, referenced_table_name, referenced_column_name
FROM information_schema.key_column_usage
WHERE table_schema='hvo' AND table_name='employees'
""")
for row in cur.fetchall():
    print(f"  {row}")

cur.close()
conn.close()
