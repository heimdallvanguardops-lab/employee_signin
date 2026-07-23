import os
from dotenv import load_dotenv
import psycopg

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

print("=== VERIFYING ADDRESSES IN DATABASE ===\n")

cur.execute("""
SELECT p.first_name, p.last_name, e.job_title, 
       e.mailing_address, e.shipping_address
FROM hvo.employees e
JOIN hvo.people p ON e.person_id = p.person_id
ORDER BY p.last_name
""")

for row in cur.fetchall():
    print(f"Employee: {row[0]} {row[1]} ({row[2]})")
    print(f"  Mailing: {row[3] or '(empty)'}")
    print(f"  Shipping: {row[4] or '(empty)'}")
    print()

cur.close()
conn.close()
