#!/usr/bin/env python3
"""
Setup Role-Based Access Control System
Maps employee job titles to accessible features and views
"""
import os
from dotenv import load_dotenv
import psycopg

load_dotenv()

conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

print("Setting up Role-Based Access Control System...\n")

# Create schema if not exists
cur.execute("CREATE SCHEMA IF NOT EXISTS hvo_admin")

# 1. Roles Table
print("[1] Creating roles table...")
cur.execute("""
CREATE TABLE IF NOT EXISTS hvo_admin.roles (
    role_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    role_name TEXT UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
)
""")
print("✓ Roles table created")

# 2. Permissions Table
print("[2] Creating permissions table...")
cur.execute("""
CREATE TABLE IF NOT EXISTS hvo_admin.permissions (
    permission_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    permission_key TEXT UNIQUE NOT NULL,
    permission_name TEXT NOT NULL,
    description TEXT,
    module TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
)
""")
print("✓ Permissions table created")

# 3. Role Permissions Mapping
print("[3] Creating role permissions mapping table...")
cur.execute("""
CREATE TABLE IF NOT EXISTS hvo_admin.role_permissions (
    role_permission_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    role_id UUID NOT NULL REFERENCES hvo_admin.roles(role_id) ON DELETE CASCADE,
    permission_id UUID NOT NULL REFERENCES hvo_admin.permissions(permission_id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(role_id, permission_id)
)
""")
print("✓ Role permissions mapping created")

# 4. Job Title to Role Mapping
print("[4] Creating job title to role mapping...")
cur.execute("""
CREATE TABLE IF NOT EXISTS hvo_admin.job_title_roles (
    mapping_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_title TEXT UNIQUE NOT NULL,
    role_id UUID NOT NULL REFERENCES hvo_admin.roles(role_id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
)
""")
print("✓ Job title to role mapping created")

# Insert default roles
print("\n[5] Inserting default roles...")
cur.execute("""
INSERT INTO hvo_admin.roles (role_name, description)
VALUES
    ('Director', 'Director of Operations - Full system access including approvals'),
    ('HR_Manager', 'HR Manager - Access to employee records and HR functions'),
    ('Employee', 'Standard Employee - Access to personal data and basic functions'),
    ('Volunteer', 'Volunteer - Limited access to assigned tasks only'),
    ('System_Admin', 'System Administrator - Full technical access')
ON CONFLICT DO NOTHING
""")
print("✓ Roles inserted")

# Insert permissions
print("[6] Inserting default permissions...")
permissions = [
    # HR Module
    ('hr.view_all_employees', 'View All Employees', 'HR', 'hr'),
    ('hr.view_employee_details', 'View Employee Details', 'HR', 'hr'),
    ('hr.edit_employee_data', 'Edit Employee Data', 'HR', 'hr'),
    ('hr.view_qualifications', 'View Employee Qualifications', 'HR', 'hr'),
    ('hr.manage_qualifications', 'Manage Qualifications', 'HR', 'hr'),
    ('hr.compliance_dashboard', 'Access Compliance Dashboard', 'HR', 'hr'),
    
    # Operations Module
    ('ops.view_dispatch', 'View Dispatch Board', 'Operations', 'operations'),
    ('ops.manage_dispatch', 'Manage Dispatch Jobs', 'Operations', 'operations'),
    ('ops.view_fleet', 'View Fleet', 'Operations', 'operations'),
    ('ops.manage_fleet', 'Manage Fleet', 'Operations', 'operations'),
    ('ops.view_drones', 'View Drones', 'Operations', 'operations'),
    ('ops.manage_drones', 'Manage Drones', 'Operations', 'operations'),
    
    # Clients & Vendors Module
    ('business.view_clients', 'View Clients', 'Business', 'business'),
    ('business.manage_clients', 'Manage Clients', 'Business', 'business'),
    ('business.view_vendors', 'View Vendors', 'Business', 'business'),
    ('business.manage_vendors', 'Manage Vendors', 'Business', 'business'),
    
    # Documents & Messages Module
    ('docs.send_message', 'Send Messages', 'Documents', 'documents'),
    ('docs.view_messages', 'View Messages', 'Documents', 'documents'),
    ('docs.approve_documents', 'Approve Documents', 'Documents', 'documents'),
    ('docs.print_document', 'Print Document', 'Documents', 'documents'),
    ('docs.classify_document', 'Classify Document as Confidential', 'Documents', 'documents'),
    
    # Employee Self-Service
    ('employee.view_profile', 'View Own Profile', 'Employee', 'employee'),
    ('employee.edit_profile', 'Edit Own Profile', 'Employee', 'employee'),
    ('employee.clock_in_out', 'Clock In/Out', 'Employee', 'employee'),
    ('employee.view_qualifications', 'View Own Qualifications', 'Employee', 'employee'),
    
    # Admin Module
    ('admin.manage_equipment', 'Manage Equipment', 'Admin', 'admin'),
    ('admin.manage_certifications', 'Manage Certifications', 'Admin', 'admin'),
    ('admin.manage_users', 'Manage Users', 'Admin', 'admin'),
    ('admin.view_audit_logs', 'View Audit Logs', 'Admin', 'admin'),
]

for perm_key, perm_name, module, _ in permissions:
    cur.execute("""
    INSERT INTO hvo_admin.permissions (permission_key, permission_name, module)
    VALUES (%s, %s, %s)
    ON CONFLICT DO NOTHING
    """, (perm_key, perm_name, module))
print(f"✓ {len(permissions)} permissions inserted")

# Get role and permission IDs
cur.execute("SELECT role_id, role_name FROM hvo_admin.roles")
roles = {row[1]: row[0] for row in cur.fetchall()}

cur.execute("""
SELECT permission_id, permission_key FROM hvo_admin.permissions
ORDER BY permission_key
""")
perms = {row[1]: row[0] for row in cur.fetchall()}

# Assign permissions to roles
print("\n[7] Assigning permissions to roles...")

# Director - Full access
director_perms = list(perms.keys())
for perm_key in director_perms:
    cur.execute("""
    INSERT INTO hvo_admin.role_permissions (role_id, permission_id)
    VALUES (%s, %s)
    ON CONFLICT DO NOTHING
    """, (roles['Director'], perms[perm_key]))

# HR Manager
hr_perms = [k for k in perms.keys() if k.startswith('hr.') or k.startswith('employee.view_profile')]
for perm_key in hr_perms:
    cur.execute("""
    INSERT INTO hvo_admin.role_permissions (role_id, permission_id)
    VALUES (%s, %s)
    ON CONFLICT DO NOTHING
    """, (roles['HR_Manager'], perms[perm_key]))

# Employee
employee_perms = [
    'employee.view_profile', 'employee.edit_profile', 'employee.clock_in_out',
    'employee.view_qualifications', 'docs.view_messages', 'docs.send_message',
    'business.view_clients', 'business.view_vendors'
]
for perm_key in employee_perms:
    if perm_key in perms:
        cur.execute("""
        INSERT INTO hvo_admin.role_permissions (role_id, permission_id)
        VALUES (%s, %s)
        ON CONFLICT DO NOTHING
        """, (roles['Employee'], perms[perm_key]))

# Volunteer - Very limited
volunteer_perms = ['employee.view_profile', 'employee.clock_in_out']
for perm_key in volunteer_perms:
    cur.execute("""
    INSERT INTO hvo_admin.role_permissions (role_id, permission_id)
    VALUES (%s, %s)
    ON CONFLICT DO NOTHING
    """, (roles['Volunteer'], perms[perm_key]))

# System Admin - Full technical access
admin_perms = list(perms.keys())
for perm_key in admin_perms:
    cur.execute("""
    INSERT INTO hvo_admin.role_permissions (role_id, permission_id)
    VALUES (%s, %s)
    ON CONFLICT DO NOTHING
    """, (roles['System_Admin'], perms[perm_key]))

print("✓ Permissions assigned to roles")

# Map job titles to roles
print("\n[8] Mapping job titles to roles...")
job_mappings = [
    ('Director of Operations', 'Director'),
    ('Head of HR', 'HR_Manager'),
    ('System Administrator', 'System_Admin'),
    ('Employee', 'Employee'),
    ('Volunteer', 'Volunteer'),
]

for job_title, role_name in job_mappings:
    cur.execute("""
    INSERT INTO hvo_admin.job_title_roles (job_title, role_id)
    VALUES (%s, %s)
    ON CONFLICT (job_title) DO UPDATE SET role_id = excluded.role_id
    """, (job_title, roles[role_name]))
print(f"✓ {len(job_mappings)} job titles mapped to roles")

# Create indexes
print("\n[9] Creating indexes...")
cur.execute("""
CREATE INDEX IF NOT EXISTS idx_role_permissions_role ON hvo_admin.role_permissions(role_id);
CREATE INDEX IF NOT EXISTS idx_job_title_roles_job_title ON hvo_admin.job_title_roles(job_title);
""")
print("✓ Indexes created")

conn.commit()

print("\n" + "="*80)
print("ROLE-BASED ACCESS CONTROL SETUP COMPLETE")
print("="*80)
print("\nRoles created:")
print("  - Director: Full access to all features")
print("  - HR_Manager: HR and employee management")
print("  - System_Admin: Technical administration")
print("  - Employee: Standard employee functions")
print("  - Volunteer: Limited to basic tasks")
print("\nJob titles mapped to roles")
print("\n")

cur.close()
conn.close()
