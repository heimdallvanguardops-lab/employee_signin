import os
from dotenv import load_dotenv
import psycopg
from werkzeug.security import generate_password_hash
import uuid

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

username = "Dan"
password = "director123"
password_hash = generate_password_hash(password)

# Try to update existing user first
cur.execute("""
    UPDATE atlas_app.app_users 
    SET password_hash = %s
    WHERE username = %s
""", (password_hash, username))

if cur.rowcount > 0:
    print(f"✓ Updated user: {username}")
else:
    # Create new user
    app_user_id = str(uuid.uuid4())
    try:
        cur.execute("""
            INSERT INTO atlas_app.app_users (app_user_id, username, display_name, password_hash, active)
            VALUES (%s, %s, %s, %s, TRUE)
        """, (app_user_id, username, "Dan", password_hash))
        print(f"✓ Created user: {username}")
    except Exception as e:
        print(f"✗ Error: {e}")

conn.commit()
print(f"\nTest Login Credentials:")
print(f"  Username: {username}")
print(f"  Password: {password}")

cur.close()
conn.close()
