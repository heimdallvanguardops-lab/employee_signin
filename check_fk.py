import os
from dotenv import load_dotenv
import psycopg

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

# Get foreign key constraint details
print("Foreign key constraints for app_users:")
cur.execute("""
SELECT tc.table_name, kcu.column_name, ccu.table_name AS foreign_table, ccu.column_name AS foreign_column
FROM information_schema.table_constraints AS tc
JOIN information_schema.key_column_usage AS kcu ON tc.constraint_name = kcu.constraint_name
JOIN information_schema.constraint_column_usage AS ccu ON ccu.constraint_name = tc.constraint_name
WHERE tc.table_schema='atlas_app' AND tc.constraint_type='FOREIGN KEY' AND tc.table_name='app_users'
""")
for row in cur.fetchall():
    print(f"  {row[0]}.{row[1]} -> {row[2]}.{row[3]}")

cur.close()
conn.close()
