#!/usr/bin/env python3
"""Add a new user to Project Atlas"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

load_dotenv(Path(__file__).parent / ".env")
from db import execute, fetch_one

def add_user(username, display_name, password):
    """Add a new user to the system"""
    try:
        # Check if user already exists
        existing = fetch_one(
            "SELECT username FROM atlas_app.app_users WHERE lower(username) = lower(%s)",
            (username,)
        )
        
        if existing:
            print(f"✗ User '{username}' already exists")
            return False
        
        # Validate password length
        if len(password) < 8:
            print("✗ Password must be at least 8 characters")
            return False
        
        # Hash password and insert user
        password_hash = generate_password_hash(password)
        
        execute(
            """INSERT INTO atlas_app.app_users 
               (username, display_name, password_hash, active) 
               VALUES (%s, %s, %s, true)""",
            (username, display_name, password_hash)
        )
        
        print(f"✓ User '{username}' created successfully")
        print(f"  Display Name: {display_name}")
        print(f"  Login: {username}")
        return True
    
    except Exception as e:
        print(f"✗ Error creating user: {str(e)}")
        return False

if __name__ == "__main__":
    print("\n╔════════════════════════════════════════════════════════════════╗")
    print("║          ADD NEW USER                                         ║")
    print("╚════════════════════════════════════════════════════════════════╝\n")
    
    username = "MyBestGal0308"
    display_name = "tracey"
    password = "Alan6matt!"
    
    success = add_user(username, display_name, password)
    
    if success:
        print("\nUser is ready to log in!")
        sys.exit(0)
    else:
        sys.exit(1)
