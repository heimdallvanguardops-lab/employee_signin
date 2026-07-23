import os
from dotenv import load_dotenv
import psycopg

load_dotenv()
conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

print("[1] Creating equipment tables...")

# Create equipment table
cur.execute("""
CREATE TABLE IF NOT EXISTS hvo.equipment (
    equipment_id SERIAL PRIMARY KEY,
    equipment_name VARCHAR(255) NOT NULL,
    equipment_type VARCHAR(100) NOT NULL,
    serial_number VARCHAR(100) UNIQUE,
    description TEXT,
    purchase_date DATE,
    purchase_cost DECIMAL(10, 2),
    maintenance_schedule VARCHAR(50),
    last_maintenance_date DATE,
    status VARCHAR(50) DEFAULT 'Available',
    location VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")

# Create equipment_assignments table
cur.execute("""
CREATE TABLE IF NOT EXISTS hvo.equipment_assignments (
    assignment_id SERIAL PRIMARY KEY,
    equipment_id INTEGER NOT NULL REFERENCES hvo.equipment(equipment_id),
    employee_id UUID NOT NULL REFERENCES hvo.employees(employee_id),
    assigned_by UUID REFERENCES hvo.employees(employee_id),
    assigned_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    return_date TIMESTAMP,
    notes TEXT,
    status VARCHAR(50) DEFAULT 'Assigned',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")

# Create indexes
cur.execute("CREATE INDEX IF NOT EXISTS idx_equipment_type ON hvo.equipment(equipment_type);")
cur.execute("CREATE INDEX IF NOT EXISTS idx_equipment_status ON hvo.equipment(status);")
cur.execute("CREATE INDEX IF NOT EXISTS idx_assignments_employee ON hvo.equipment_assignments(employee_id);")
cur.execute("CREATE INDEX IF NOT EXISTS idx_assignments_equipment ON hvo.equipment_assignments(equipment_id);")
cur.execute("CREATE INDEX IF NOT EXISTS idx_assignments_status ON hvo.equipment_assignments(status);")

conn.commit()
print("✓ Equipment tables created successfully")

# Add sample equipment
print("\n[2] Adding sample equipment...")

sample_equipment = [
    ("Laptop Computer", "Computer", "LP-2026-001", "Dell XPS 15 - i7 processor, 16GB RAM", "2025-03-15", 1299.99, "Annual", "2026-03-15", "Available", "Tech Office"),
    ("Mobile Radio", "Communication", "MR-HVO-2026-01", "Motorola APX 6500 Two-Way Radio", "2024-06-20", 2450.00, "Quarterly", "2026-07-01", "Available", "Dispatch Center"),
    ("Tactical Vest", "Personal Protective Equipment", "TV-HVO-001", "Level III Body Armor Vest with carrier", "2025-01-10", 899.99, "Annual", "2026-01-15", "Available", "Equipment Locker"),
    ("First Aid Kit", "Medical", "FK-HVO-2026", "Complete field medical response kit", "2025-08-22", 250.00, "Monthly", "2026-07-20", "Available", "Medical Bay"),
]

for name, eq_type, serial, desc, purchase_date, cost, maintenance, last_maint, status, location in sample_equipment:
    try:
        cur.execute("""
            INSERT INTO hvo.equipment 
            (equipment_name, equipment_type, serial_number, description, purchase_date, purchase_cost, 
             maintenance_schedule, last_maintenance_date, status, location)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (serial_number) DO NOTHING
        """, (name, eq_type, serial, desc, purchase_date, cost, maintenance, last_maint, status, location))
        print(f"  ✓ Added: {name} ({serial})")
    except Exception as e:
        print(f"  ⚠ {name}: {e}")

conn.commit()
print("\n[3] Sample equipment added")

# Show equipment summary
cur.execute("""
    SELECT equipment_id, equipment_name, equipment_type, serial_number, status, location
    FROM hvo.equipment
    ORDER BY equipment_id
""")

print("\n[4] Equipment Inventory:")
for row in cur.fetchall():
    print(f"  {row[0]}: {row[1]} | Type: {row[2]} | Serial: {row[3]} | Status: {row[4]} | Location: {row[5]}")

cur.close()
conn.close()

print("\n✓ EQUIPMENT MANAGEMENT SYSTEM SETUP COMPLETE")
