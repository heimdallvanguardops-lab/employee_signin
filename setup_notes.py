#!/usr/bin/env python3
"""Create employee notes table and add permissions"""

from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

load_dotenv(Path.cwd() / '.env')
from db import execute, fetch_one, fetch_all

def setup_notes():
    """Create employee notes table"""
    try:
        # Create the employee_notes table
        execute("""
            CREATE TABLE IF NOT EXISTS hvo.employee_notes (
                note_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
                employee_id uuid NOT NULL REFERENCES hvo.employees(employee_id) ON DELETE CASCADE,
                created_by uuid NOT NULL REFERENCES atlas_app.app_users(app_user_id),
                note_text text NOT NULL,
                note_type varchar(50) DEFAULT 'general',
                created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
                updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
            )
        """)
        print("✓ Created employee_notes table")
        
        # Create index
        execute("""
            CREATE INDEX IF NOT EXISTS ix_employee_notes_employee_id 
            ON hvo.employee_notes(employee_id, created_at DESC)
        """)
        print("✓ Created index on employee_notes")
        
        return True
    
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

if __name__ == "__main__":
    print("\n╔════════════════════════════════════════════════════════════════╗")
    print("║          SETUP EMPLOYEE NOTES                                ║")
    print("╚════════════════════════════════════════════════════════════════╝\n")
    
    setup_notes()
