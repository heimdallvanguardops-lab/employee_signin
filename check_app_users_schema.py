import os
from dotenv import load_dotenv
import psycopg

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

# Get the columns of app_users table
cur.execute("""
    SELECT column_name, data_type, is_nullable
    FROM information_schema.columns
    WHERE table_schema = 'atlas_app' AND table_name = 'app_users'
    ORDER BY ordinal_position
""")
columns = cur.fetchall()
print("app_users table columns:")
for col in columns:
    nullable = "NULL" if col[2] == 'YES' else "NOT NULL"
    print(f"  {col[0]}: {col[1]} ({nullable})")

cur.close()
conn.close()
