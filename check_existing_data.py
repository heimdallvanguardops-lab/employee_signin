import os
from dotenv import load_dotenv
import psycopg

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

# Check existing organizations
cur.execute("SELECT organization_id FROM hvo.organizations")
orgs = cur.fetchall()
print("Organizations:")
for org in orgs:
    print(f"  {org[0]}")

# Check existing employees
cur.execute("""
    SELECT e.employee_id, p.first_name, p.last_name, e.job_title 
    FROM hvo.employees e
    JOIN hvo.people p ON e.person_id = p.person_id
""")
employees = cur.fetchall()
print("\nExisting Employees:")
for emp in employees:
    print(f"  {emp[0]}: {emp[1]} {emp[2]} ({emp[3]})")

# Check app_users
cur.execute("SELECT app_user_id, username, display_name FROM atlas_app.app_users")
users = cur.fetchall()
print("\nApp Users:")
for user in users:
    print(f"  {user[0]}: {user[1]} ({user[2]})")

cur.close()
conn.close()
