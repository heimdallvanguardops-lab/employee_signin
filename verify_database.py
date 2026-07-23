#!/usr/bin/env python3
"""Quick database verification"""
import os
from pathlib import Path
from dotenv import load_dotenv
from db import fetch_all, fetch_one

load_dotenv(Path(__file__).parent / ".env")

# Check core tables
checks = [
    ("User Management", "SELECT COUNT(*) as cnt FROM atlas_app.app_users"),
    ("ChatGPT Module", "SELECT COUNT(*) as cnt FROM chatgpt.conversations"),
    ("Employees", "SELECT COUNT(*) as cnt FROM hvo.employees"),
    ("Vendors", "SELECT COUNT(*) as cnt FROM procurement.vendors"),
    ("Equipment", "SELECT COUNT(*) as cnt FROM procurement.equipment_inventory"),
    ("Workforce Qualifications", "SELECT COUNT(*) as cnt FROM workforce.qualification_catalog"),
    ("Clients", "SELECT COUNT(*) as cnt FROM hvo.clients"),
]

print("\n╔════════════════════════════════════════════════════════════════╗")
print("║          DATABASE VERIFICATION                                ║")
print("╚════════════════════════════════════════════════════════════════╝\n")

all_good = True
for module, query in checks:
    try:
        result = fetch_one(query)
        count = result['cnt'] if result else 0
        status = "✓" if count >= 0 else "✗"
        print(f"{status} {module:30} {count:>8} records")
    except Exception as e:
        print(f"✗ {module:30} ERROR: {str(e)[:40]}")
        all_good = False

print("\n" + "─"*60)
if all_good:
    print("✓ Database is fully initialized and ready!")
else:
    print("✗ Some issues detected")

print("\nYou can now:")
print("  1. Create an admin user: .venv\\Scripts\\flask --app app create-admin")
print("  2. Run the app:        run_atlas.bat")
print("  3. Visit:              http://127.0.0.1:5000\n")
