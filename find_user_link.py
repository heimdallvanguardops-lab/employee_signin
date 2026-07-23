import os
from dotenv import load_dotenv
import psycopg

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

# Look for any tables that might link app_users to employees
print("=== SEARCHING FOR LINKS BETWEEN APP_USERS AND EMPLOYEES ===\n")

# Check if there's a people table that both link to
print("Checking hvo.people table structure:")
cur.execute("""
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_schema='hvo' AND table_name='people'
LIMIT 20
""")
for col in cur.fetchall():
    print(f"  {col[0]}: {col[1]}")

# Check for any foreign keys involving app_users or people
print("\n\nSearching for relationships...")
cur.execute("""
SELECT constraint_type, constraint_name
FROM information_schema.table_constraints
WHERE table_schema IN ('atlas_app', 'hvo')
AND table_name IN ('app_users', 'people', 'employees')
""")
for row in cur.fetchall():
    print(f"  {row[0]}: {row[1]}")

# Check if people table has any unique identifiers that link to app_users
print("\n\nChecking hvo.people for linking columns:")
cur.execute("""
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_schema='hvo' AND table_name='people'
ORDER BY ordinal_position
""")
for col in cur.fetchall():
    print(f"  {col[0]}: {col[1]}")

# Let's see if we can join through the display_name/first_name
print("\n\nSample join attempt - matching display_name with names:")
cur.execute("""
SELECT u.app_user_id, u.display_name, u.username,
       p.person_id, p.first_name, p.last_name,
       e.employee_id, e.job_title
FROM atlas_app.app_users u
LEFT JOIN hvo.people p ON (u.display_name = p.first_name OR u.display_name = CONCAT(p.first_name, ' ', p.last_name))
LEFT JOIN hvo.employees e ON p.person_id = e.person_id
""")
for row in cur.fetchall():
    print(f"  User: {row[0]} ({row[1]}) -> Person: {row[3]} ({row[4]} {row[5]}) -> Employee: {row[6]} ({row[7]})")

cur.close()
conn.close()
