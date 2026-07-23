#!/usr/bin/env python3
"""Add Tracey as an employee"""

import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

load_dotenv(Path(__file__).parent / ".env")
from db import execute, fetch_one

def add_employee():
    """Add Tracey as an employee"""
    try:
        # First, check if Tracey already exists as a person
        existing_person = fetch_one(
            "SELECT person_id FROM hvo.people WHERE lower(first_name) = 'tracey' AND lower(last_name) = 'staff'",
            ()
        )
        
        if not existing_person:
            # Create person record using execute
            execute(
                """INSERT INTO hvo.people 
                   (first_name, last_name, email)
                   VALUES (%s, %s, %s)""",
                ("tracey", "staff", "tracey@hvo-eims.local")
            )
            # Now fetch the created person
            person = fetch_one(
                "SELECT person_id FROM hvo.people WHERE lower(first_name) = 'tracey' AND lower(last_name) = 'staff'",
                ()
            )
            if not person:
                print("✗ Error creating person record")
                return False
            person_id = person['person_id']
            print(f"✓ Created person record")
        else:
            person_id = existing_person['person_id']
            print(f"✓ Person record exists")
        
        # Check if employee already exists
        existing_emp = fetch_one(
            "SELECT employee_id FROM hvo.employees WHERE person_id = %s",
            (person_id,)
        )
        
        if existing_emp:
            print(f"✗ Tracey is already an employee")
            return False
        
        # Get HVO organization
        hvo_org = fetch_one(
            "SELECT organization_id FROM hvo.organizations WHERE lower(display_name) = 'hvo'",
            ()
        )
        
        if not hvo_org:
            print("✗ HVO organization not found")
            return False
        
        org_id = hvo_org['organization_id']
        
        # Generate employee number
        last_emp = fetch_one(
            "SELECT MAX(CAST(employee_number AS INTEGER)) as max_num FROM hvo.employees WHERE employee_number ~ '^[0-9]+$'"
        )
        emp_num = str((last_emp['max_num'] or 0) + 1).zfill(4)
        
        # Create employee record using execute
        execute(
            """INSERT INTO hvo.employees 
               (person_id, employer_organization_id, employee_number, job_title, department, employment_status, employment_category, hire_date)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (person_id, org_id, emp_num, "Head of HR", "HR", "active", "full_time", datetime.now().date())
        )
        
        print(f"\n✓ Employee created successfully!")
        print(f"  Employee ID: {person_id}")
        print(f"  Employee #: {emp_num}")
        print(f"  Name: Tracey Staff")
        print(f"  Title: Head of HR")
        print(f"  Department: HR")
        print(f"  Status: Active")
        print(f"  Category: Full-Time")
        print(f"  Hire Date: {datetime.now().date()}")
        print(f"\n  Responsibilities: Payroll & Billing")
        
        return True
    
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

if __name__ == "__main__":
    print("\n╔════════════════════════════════════════════════════════════════╗")
    print("║          ADD TRACEY AS EMPLOYEE                              ║")
    print("╚════════════════════════════════════════════════════════════════╝\n")
    
    add_employee()
