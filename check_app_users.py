import os
from dotenv import load_dotenv
import psycopg

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

# Check app_users columns
print('APP_USERS table columns:')
cur.execute("""
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_schema='atlas_app' AND table_name='app_users'
ORDER BY ordinal_position
""")
for col in cur.fetchall():
    print(f'  - {col[0]}: {col[1]}')

cur.close()
conn.close()
