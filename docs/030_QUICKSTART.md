# Module 030: Quick Start Guide

## What's Included

**Module 030** adds vendor management, certifications, equipment tracking, and drone bay operations to Project Atlas.

## Files Created

1. **030_01_procurement_vendor_certifications.sql** - Main database schema
2. **030_02_verify_procurement.sql** - Verification and testing queries
3. **030_VENDOR_CERTIFICATION_EQUIPMENT_SYSTEM.md** - Full documentation

## Installation (3 Steps)

### Step 1: Deploy Schema
```powershell
cd C:\Users\drtho\OneDrive\Desktop\Project_Atlas
psql -U postgres -d hvo-eims -h localhost -f sql/030_01_procurement_vendor_certifications.sql
```

**What it creates:**
- Procurement schema
- 14 database tables
- 4 operational views
- 2 business functions
- 14 sample vendors (Ocala area)
- All indexes and constraints

### Step 2: Verify Installation
```powershell
psql -U postgres -d hvo-eims -h localhost -f sql/030_02_verify_procurement.sql
```

**Output should show:**
- ✓ Procurement schema exists
- ✓ 14 tables created
- ✓ 4 views accessible
- ✓ 2 functions registered
- ✓ 14 vendors loaded

### Step 3: You're Done!
The system is ready to use.

## Key Features

### 1. Find Vendors by Location
```sql
SELECT * FROM procurement.find_vendors_by_radius('34452', 40, 'Drone Equipment');
```

### 2. View Available Drones
```sql
SELECT * FROM procurement.available_drones;
```

### 3. Check Drone Bay Capacity
```sql
SELECT * FROM procurement.drone_bay_capacity;
```

### 4. Browse Vendors
```sql
SELECT * FROM procurement.vendor_directory_34452;
```

## Vendor Categories Available

- ✅ Ambulance Sales & Rehab
- ✅ Two-Way Radio Equipment & Installation
- ✅ Drone Equipment & Sales
- ✅ Training & Certifications
- ✅ Electronics & Computers
- ✅ Safety Equipment

## Certifications Tracked

- ✅ FAA Part 107 (Drone Operation)
- ✅ Commercial Pilot License
- ✅ First Aid/CPR
- ✅ Two-Way Radio Operations
- ✅ Agricultural Drone Operation
- ✅ Emergency Response
- ✅ OSHA Safety Compliance
- ✅ 5 more...

## Drone Bays Configured

| Bay | Type | Capacity | Location |
|-----|------|----------|----------|
| Bay 1 | Light Commercial | 5 drones | Rear Facility |
| Bay 2 | Agricultural | 3 drones | Rear Facility |
| Bay 3 | Mixed Operations | 5 drones total | Rear Facility |

## Sample Data Included

✅ 14 vendors in Ocala/Marion County area (within 40 miles of 34452)  
✅ 12 certification programs with requirements  
✅ 3 fully configured drone bays  
✅ 8 equipment type categories  

## Next Steps

1. **Research actual vendors** in your area and add them
2. **Update coordinates** for accurate distance calculations
3. **Add your equipment** to inventory
4. **Link equipment to drone bays**
5. **Assign certifications** to employees (via HR module)

## Common Queries

### Find ambulance vendors nearby
```sql
SELECT vendor_name, phone, email 
FROM procurement.vendor_directory_34452 
WHERE category_name LIKE 'Ambulance%';
```

### Check drone readiness
```sql
SELECT equipment_name, bay_name, status 
FROM procurement.available_drones 
WHERE status = 'operational';
```

### View bay status
```sql
SELECT bay_name, light_drones_available, ag_drones_available 
FROM procurement.drone_bay_capacity;
```

### Find all certifications needing renewal
```sql
SELECT certification_name, renewal_frequency_months 
FROM procurement.certifications 
WHERE renewal_frequency_months IS NOT NULL 
ORDER BY renewal_frequency_months;
```

## Integration with Other Modules

**With HR Module (Future):**
- Track employee certifications
- Verify job qualifications
- Manage training assignments

**With Dispatch Module (Future):**
- Check equipment availability
- Verify crew certifications
- Optimal resource assignment

**With Billing Module (Future):**
- Track equipment usage costs
- Vendor invoice management
- Maintenance expense allocation

## Important Notes

- **Latitude/Longitude** are stored with precision for accurate distance calculations
- **Vendor Performance Ratings** are tracked from 0.00 to 5.00
- **Certifications** have renewal frequencies (most 24 months)
- **Equipment Status** must be "operational" for dispatch
- **Drone Bays** have maximum capacities - cannot exceed

## Troubleshooting

**Q: Vendors not showing in radius search?**
A: Check that vendor has lat/long and is_active = TRUE

**Q: Bay capacity seems wrong?**
A: Run verification script to check drone bay assignments

**Q: Certification not appearing?**
A: Verify certification_id exists in certifications table

**Q: Equipment not in available_drones view?**
A: Check equipment_type contains "Drone" and status = 'operational'

## File Locations

```
Project_Atlas/
├── sql/
│   ├── 030_01_procurement_vendor_certifications.sql
│   └── 030_02_verify_procurement.sql
├── docs/
│   └── 030_VENDOR_CERTIFICATION_EQUIPMENT_SYSTEM.md
└── Project_Atlas_Conversations.txt
```

## Support

For detailed documentation, see: `030_VENDOR_CERTIFICATION_EQUIPMENT_SYSTEM.md`

---

**Ready to deploy!** Copy both SQL files into your database and you're good to go.
