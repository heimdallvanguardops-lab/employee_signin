#!/usr/bin/env python3
"""Update Tracey's name to Tracey Devane"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")
from db import execute, fetch_one

def update_employee_name():
    """Update Tracey's name"""
    try:
        # Find Tracey's person record
        person = fetch_one(
            "SELECT person_id, first_name, last_name FROM hvo.people WHERE lower(first_name) = 'tracey' AND lower(last_name) = 'staff'",
            ()
        )
        
        if not person:
            print("✗ Tracey not found")
            return False
        
        person_id = person['person_id']
        old_name = f"{person['first_name']} {person['last_name']}"
        
        # Update the name
        execute(
            "UPDATE hvo.people SET first_name = %s, last_name = %s WHERE person_id = %s",
            ("Tracey", "Devane", person_id)
        )
        
        print(f"✓ Name updated successfully!")
        print(f"  Old name: {old_name}")
        print(f"  New name: Tracey Devane")
        
        return True
    
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

if __name__ == "__main__":
    print("\n╔════════════════════════════════════════════════════════════════╗")
    print("║          UPDATE EMPLOYEE NAME                                ║")
    print("╚════════════════════════════════════════════════════════════════╝\n")
    
    update_employee_name()
