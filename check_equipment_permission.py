import os
from dotenv import load_dotenv
import psycopg

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

# Check if admin.manage_equipment permission exists
cur.execute("""
    SELECT permission_id, permission_key FROM hvo_admin.permissions 
    WHERE permission_key = 'admin.manage_equipment'
""")
result = cur.fetchone()

if result:
    print(f"✓ Permission exists: {result}")
else:
    print("⚠ Permission 'admin.manage_equipment' not found - adding it...")
    
    # Get the admin module ID first
    cur.execute("SELECT module_id FROM hvo_admin.modules WHERE module_name = 'admin'")
    module = cur.fetchone()
    
    if module:
        # Insert the permission
        cur.execute("""
            INSERT INTO hvo_admin.permissions (module_id, permission_key, description)
            VALUES (%s, 'admin.manage_equipment', 'Manage equipment inventory and assignments')
        """, (module[0],))
        conn.commit()
        print("✓ Permission added")
        
        # Assign to Director and System_Admin roles
        cur.execute("""
            SELECT role_id FROM hvo_admin.roles 
            WHERE role_name IN ('Director', 'System_Admin')
        """)
        roles = cur.fetchall()
        
        # Get the permission we just created
        cur.execute("""
            SELECT permission_id FROM hvo_admin.permissions 
            WHERE permission_key = 'admin.manage_equipment'
        """)
        perm = cur.fetchone()
        
        if perm and roles:
            for role in roles:
                try:
                    cur.execute("""
                        INSERT INTO hvo_admin.role_permissions (role_id, permission_id)
                        VALUES (%s, %s)
                        ON CONFLICT DO NOTHING
                    """, (role[0], perm[0]))
                except:
                    pass
            conn.commit()
            print(f"✓ Permission assigned to {len(roles)} roles")

cur.close()
conn.close()
