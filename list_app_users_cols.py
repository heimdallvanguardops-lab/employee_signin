import os
from dotenv import load_dotenv
import psycopg

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

# List ALL columns in app_users
print("All columns in atlas_app.app_users:")
cur.execute("""
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema='atlas_app' AND table_name='app_users'
ORDER BY ordinal_position
""")
for i, col in enumerate(cur.fetchall(), 1):
    print(f"{i}. {col[0]}: {col[1]} (nullable: {col[2]})")

cur.close()
conn.close()
