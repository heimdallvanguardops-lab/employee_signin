#!/usr/bin/env python3
"""
Database Integrity Check Script
Checks for errors, duplicates, and data integrity issues
"""
import os
from dotenv import load_dotenv
import psycopg

load_dotenv()

conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

print("=" * 80)
print("DATABASE INTEGRITY CHECK")
print("=" * 80)

# Check 1: Verify address columns exist
print("\n[1] CHECKING ADDRESS COLUMNS IN HVO.EMPLOYEES...")
cur.execute("""
SELECT column_name, data_type, is_nullable 
FROM information_schema.columns 
WHERE table_schema='hvo' AND table_name='employees' 
AND column_name IN ('mailing_address', 'shipping_address')
ORDER BY column_name
""")
address_cols = cur.fetchall()
if len(address_cols) == 2:
    print("✓ Both address columns exist:")
    for col in address_cols:
        print(f"  - {col[0]}: {col[1]} (nullable: {col[2]})")
else:
    print(f"✗ ERROR: Only {len(address_cols)}/2 address columns found")
    if address_cols:
        for col in address_cols:
            print(f"  Found: {col[0]}")

# Check 2: Look for duplicate employees
print("\n[2] CHECKING FOR DUPLICATE EMPLOYEES...")
cur.execute("""
SELECT p.first_name, p.last_name, e.employee_number, COUNT(*) as count
FROM hvo.employees e
JOIN hvo.people p ON e.person_id = p.person_id
GROUP BY p.first_name, p.last_name, e.employee_number
HAVING COUNT(*) > 1
ORDER BY count DESC
""")
dupes = cur.fetchall()
if dupes:
    print(f"✗ Found {len(dupes)} duplicate employee records:")
    for dupe in dupes:
        print(f"  - {dupe[0]} {dupe[1]} (#{dupe[2]}): {dupe[3]} records")
else:
    print("✓ No duplicate employees found")

# Check 3: Check for NULL employee_ids
print("\n[3] CHECKING FOR NULL EMPLOYEE IDS...")
cur.execute("""
SELECT COUNT(*) FROM hvo.employees WHERE employee_id IS NULL
""")
null_count = cur.fetchone()[0]
if null_count > 0:
    print(f"✗ Found {null_count} employees with NULL employee_id")
else:
    print("✓ No NULL employee_ids found")

# Check 4: Check job_title integrity
print("\n[4] CHECKING JOB_TITLE INTEGRITY...")
cur.execute("""
SELECT job_title, COUNT(*) as count FROM hvo.employees 
WHERE job_title IS NOT NULL
GROUP BY job_title ORDER BY count DESC
""")
titles = cur.fetchall()
print(f"Job titles in database ({len(titles)} unique):")
for title, count in titles:
    print(f"  - {title}: {count} employees")
    
# Check for NULL job titles
cur.execute("SELECT COUNT(*) FROM hvo.employees WHERE job_title IS NULL")
null_titles = cur.fetchone()[0]
if null_titles > 0:
    print(f"⚠ {null_titles} employees with NULL job_title")

# Check 5: Look for orphaned records
print("\n[5] CHECKING FOR ORPHANED RECORDS...")
cur.execute("""
SELECT COUNT(DISTINCT e.person_id) FROM hvo.employees e
WHERE e.person_id NOT IN (SELECT person_id FROM hvo.people WHERE person_id IS NOT NULL)
AND e.person_id IS NOT NULL
""")
orphaned = cur.fetchone()[0]
if orphaned > 0:
    print(f"✗ {orphaned} employees with invalid person_id (orphaned people)")
else:
    print("✓ All employees have valid person_id references")

# Check 7: Sample address data
print("\n[6] CHECKING SAMPLE ADDRESS DATA...")
cur.execute("""
SELECT e.employee_id, p.first_name, p.last_name, 
       e.mailing_address, e.shipping_address
FROM hvo.employees e
JOIN hvo.people p ON e.person_id = p.person_id
LIMIT 5
""")
samples = cur.fetchall()
print(f"Sample records ({len(samples)}):")
for emp in samples:
    mailing = (emp[3][:30] + "...") if emp[3] and len(emp[3]) > 30 else (emp[3] or "(empty)")
    shipping = (emp[4][:30] + "...") if emp[4] and len(emp[4]) > 30 else (emp[4] or "(empty)")
    print(f"  - {emp[1]} {emp[2]}: mailing='{mailing}', shipping='{shipping}'")

# Check 8: Check for data anomalies in other tables
print("\n[7] CHECKING OTHER TABLE INTEGRITY...")

# Check licenses for expired records (if table exists)
cur.execute("""
SELECT COUNT(*) FROM information_schema.tables 
WHERE table_schema='hvo' AND table_name='licenses'
""")
if cur.fetchone()[0] > 0:
    cur.execute("""
    SELECT COUNT(*) FROM hvo.licenses 
    WHERE expiration_date < CURRENT_DATE AND expiration_date IS NOT NULL
    """)
    expired_licenses = cur.fetchone()[0]
    print(f"Expired licenses: {expired_licenses}")

# Check qualifications for expired records (if table exists)
cur.execute("""
SELECT COUNT(*) FROM information_schema.tables 
WHERE table_schema='hvo' AND table_name='qualifications'
""")
if cur.fetchone()[0] > 0:
    cur.execute("""
    SELECT COUNT(*) FROM hvo.qualifications 
    WHERE expiration_date < CURRENT_DATE AND expiration_date IS NOT NULL
    """)
    expired_quals = cur.fetchone()[0]
    print(f"Expired qualifications: {expired_quals}")

# Check 9: Verify people table integrity
print("\n[8] CHECKING PEOPLE TABLE INTEGRITY...")
cur.execute("""
SELECT COUNT(*) FROM hvo.people WHERE person_id IS NULL
""")
null_people = cur.fetchone()[0]
if null_people > 0:
    print(f"✗ {null_people} people records with NULL person_id")
else:
    print("✓ All people have valid person_id")

cur.execute("""
SELECT COUNT(*) FROM hvo.people WHERE first_name IS NULL OR last_name IS NULL
""")
null_names = cur.fetchone()[0]
if null_names > 0:
    print(f"⚠ {null_names} people records with missing names")
else:
    print("✓ All people have names")

# Summary
print("\n" + "=" * 80)
print("DATABASE CHECK COMPLETE")
print("=" * 80)
print("\nSummary:")
print(f"  - Address columns: {'✓ OK' if len(address_cols) == 2 else '✗ ISSUE'}")
print(f"  - Duplicate employees: {'✓ OK' if not dupes else '✗ FOUND DUPLICATES'}")
print(f"  - NULL employee IDs: {'✓ OK' if null_count == 0 else '✗ FOUND NULLS'}")
print(f"  - Orphaned people references: {'✓ OK' if orphaned == 0 else '✗ FOUND ORPHANS'}")
print(f"  - People table integrity: {'✓ OK' if (null_people == 0 and null_names == 0) else '✗ ISSUES FOUND'}")
print("\n")

cur.close()
conn.close()
