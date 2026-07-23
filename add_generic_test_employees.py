#!/usr/bin/env python3
"""
Add Generic Test Employees for Each Role
Creates test employees and corresponding app_users for roles without assignments
"""
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
import psycopg
from werkzeug.security import generate_password_hash

load_dotenv()

conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

print("Setting up generic test employees...\n")

# Check existing employees
print("[1] Checking existing employees and roles...")
cur.execute("""
SELECT DISTINCT job_title, COUNT(*) as count
FROM hvo.employees
GROUP BY job_title
ORDER BY job_title
""")
existing = {row[0]: row[1] for row in cur.fetchall()}
print(f"Existing employees: {existing}")

# Define roles that need test employees
test_employees = [
    {
        'first_name': 'System',
        'last_name': 'Administrator',
        'email': 'admin@hvo.example.com',
        'phone': '555-0100',
        'job_title': 'System Administrator',
        'department': 'IT Operations',
        'employment_status': 'Active',
        'employment_category': 'Full-Time',
        'employee_number': 'EMP-003',
        'username': 'SysAdmin001',
        'display_name': 'System',
        'password': 'SysAdmin@2026Secure',
    },
    {
        'first_name': 'Generic',
        'last_name': 'Employee',
        'email': 'employee@hvo.example.com',
        'phone': '555-0200',
        'job_title': 'Employee',
        'department': 'Operations',
        'employment_status': 'Active',
        'employment_category': 'Full-Time',
        'employee_number': 'EMP-004',
        'username': 'GenericEmp001',
        'display_name': 'Generic',
        'password': 'Employee@2026Test',
    },
    {
        'first_name': 'Volunteer',
        'last_name': 'Contributor',
        'email': 'volunteer@hvo.example.com',
        'phone': '555-0300',
        'job_title': 'Volunteer',
        'department': 'Community',
        'employment_status': 'Active',
        'employment_category': 'Part-Time',
        'employee_number': 'VOL-001',
        'username': 'VolunteerUser001',
        'display_name': 'Volunteer',
        'password': 'Volunteer@2026Test',
    },
]

print("\n[2] Creating generic test employees...")
created_count = 0

for emp_data in test_employees:
    job_title = emp_data['job_title']
    
    # Check if this job title already has employees
    if job_title in existing and existing[job_title] > 0:
        print(f"[SKIP] {job_title}: Already has {existing[job_title]} employee(s), skipping")
        continue
    
    print(f"\n  Creating {job_title}...")
    
    # Create person record
    person_id = None
    cur.execute("""
    INSERT INTO hvo.people (first_name, last_name, email, phone, is_active)
    VALUES (%s, %s, %s, %s, TRUE)
    RETURNING person_id
    """, (emp_data['first_name'], emp_data['last_name'], emp_data['email'], emp_data['phone']))
    person_id = cur.fetchone()[0]
    print(f"    ✓ Person created: {person_id}")
    
    # Create employee record
    employee_id = None
    cur.execute("""
    INSERT INTO hvo.employees (
        person_id, employee_number, job_title, department,
        employment_status, employment_category, is_exempt, hire_date
    )
    VALUES (%s, %s, %s, %s, %s, %s, FALSE, CURRENT_DATE)
    RETURNING employee_id
    """, (
        person_id,
        emp_data['employee_number'],
        emp_data['job_title'],
        emp_data['department'],
        emp_data['employment_status'],
        emp_data['employment_category'],
    ))
    employee_id = cur.fetchone()[0]
    print(f"    ✓ Employee created: {employee_id}")
    
    # Create app_user record
    app_user_id = None
    try:
        cur.execute("""
        INSERT INTO atlas_app.app_users (
            person_id, username, display_name, password_hash, active
        )
        VALUES (%s, %s, %s, %s, TRUE)
        RETURNING app_user_id
        """, (
            person_id,
            emp_data['username'],
            emp_data['display_name'],
            generate_password_hash(emp_data['password']),
        ))
        app_user_id = cur.fetchone()[0]
        print(f"    ✓ App user created: {app_user_id}")
        print(f"    ✓ Login credentials: {emp_data['username']} / {emp_data['password']}")
    except Exception as e:
        print(f"    ! App user creation failed: {str(e)}")
    
    created_count += 1

# Verify all assignments
print("\n[3] Verifying role assignments...")
cur.execute("""
SELECT DISTINCT e.job_title, COUNT(*) as count
FROM hvo.employees e
GROUP BY e.job_title
ORDER BY e.job_title
""")
final = {row[0]: row[1] for row in cur.fetchall()}
print("Final employee distribution:")
for role, count in sorted(final.items()):
    print(f"  - {role}: {count} employee(s)")

conn.commit()

print("\n" + "="*80)
print("GENERIC TEST EMPLOYEES ADDED")
print("="*80)
print(f"\nCreated {created_count} new test employee(s)")
print("\nTest Employee Credentials:")
print("-" * 80)
for emp_data in test_employees:
    # Check if it was created
    cur.execute(
        "SELECT employee_id FROM hvo.employees WHERE employee_number = %s",
        (emp_data['employee_number'],)
    )
    if cur.fetchone():
        print(f"\nRole: {emp_data['job_title']}")
        print(f"  Name: {emp_data['first_name']} {emp_data['last_name']}")
        print(f"  Email: {emp_data['email']}")
        print(f"  Username: {emp_data['username']}")
        print(f"  Password: {emp_data['password']}")
        print(f"  Number: {emp_data['employee_number']}")

print("\n")

cur.close()
conn.close()
