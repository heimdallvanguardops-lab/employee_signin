import os
from dotenv import load_dotenv
import psycopg
from werkzeug.security import generate_password_hash
import uuid

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

# Get first organization
cur.execute("SELECT organization_id FROM hvo.organizations LIMIT 1")
org = cur.fetchone()
org_id = org[0] if org else None

if not org_id:
    print("No organization found!")
    cur.close()
    conn.close()
    exit(1)

print(f"[1] Using organization: {org_id}")

# Check if "Dan" already has a person record
cur.execute("SELECT person_id FROM hvo.people WHERE first_name = 'Dan' AND last_name = 'Hoffman'")
person = cur.fetchone()

if person:
    person_id = person[0]
    print(f"[2] Found existing person: {person_id}")
else:
    person_id = str(uuid.uuid4())
    cur.execute("""
        INSERT INTO hvo.people (person_id, first_name, last_name, email)
        VALUES (%s, 'Dan', 'Hoffman', 'dan@hvo.example.com')
    """, (person_id,))
    conn.commit()
    print(f"[2] Created person: {person_id}")

# Create or update app_user
username = "Dan"
password = "director123"
password_hash = generate_password_hash(password)

cur.execute("SELECT app_user_id FROM atlas_app.app_users WHERE username = %s", (username,))
user = cur.fetchone()

if user:
    # Update password
    cur.execute("""
        UPDATE atlas_app.app_users 
        SET password_hash = %s
        WHERE username = %s
    """, (password_hash, username))
    print(f"[3] Updated user credentials: {username}")
else:
    # Create new user
    app_user_id = str(uuid.uuid4())
    cur.execute("""
        INSERT INTO atlas_app.app_users (app_user_id, person_id, username, display_name, password_hash, active)
        VALUES (%s, %s, %s, %s, %s, TRUE)
    """, (app_user_id, person_id, username, "Dan", password_hash))
    print(f"[3] Created user: {username}")

conn.commit()

print(f"\n✓ Test Director User Created/Updated:")
print(f"  Username: {username}")
print(f"  Password: {password}")

cur.close()
conn.close()
