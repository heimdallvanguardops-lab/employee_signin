# Project Atlas - Module 030: Vendor, Certification & Equipment Management

## Overview

Module 030 establishes comprehensive vendor management, certification tracking, and equipment inventory systems for Project Atlas. It enables:

- **Vendor Management**: Track vendors by category with location-based queries
- **Geographic Sourcing**: Find vendors within 40-mile radius of any location (starting with 34452 - Ocala, FL area)
- **Certification Programs**: Manage all required certifications and training
- **Equipment Inventory**: Track all drones, vehicles, and equipment
- **Drone Bay Management**: Organize three drone bays with capacity tracking
- **Performance Tracking**: Monitor vendor performance and compliance

## Module Components

### 1. Vendor Management System

#### Vendor Categories
Available vendor types in the system:
- Ambulance Sales
- Ambulance Rehab
- Two-Way Radio Equipment
- Radio Installation
- Radio Certification
- Drone Equipment
- Drone Sales - Agricultural
- Drone Sales - Commercial
- Drone Installation
- Drone Certification Training
- Electronics & Computers
- Computer Installation
- Training Centers
- Medical Training
- Safety Equipment
- Uniform Manufacturing
- Maintenance Services

#### Vendor Records Include:
- Basic company information
- Contact details and personnel
- Geographic location (latitude/longitude for radius queries)
- Business license and expiration
- Insurance information and bonding
- Performance ratings
- Active/inactive status

#### Geographic Sourcing
Query function: `find_vendors_by_radius(zip_code, radius_miles, category_filter)`

Example:
```sql
SELECT * FROM procurement.find_vendors_by_radius('34452', 40, 'Drone Equipment');
```

Returns all vendors within 40 miles of 34452 zip code that sell drone equipment.

### 2. Certification System

#### Available Certifications
- **FAA Part 107** - Remote Pilot certification (40 hours, 24-month renewal)
- **Commercial Pilot License** - Full CPL (60 hours, 24-month renewal)
- **First Aid/CPR** - Basic medical (8 hours, 24-month renewal)
- **HAZMAT Awareness** - Hazardous materials (4 hours, 24-month renewal)
- **Two-Way Radio Operator** - Basic radio operations (8 hours, no expiration)
- **Advanced Radio Operations** - Multi-frequency expertise (20 hours, 24-month renewal)
- **Agricultural Drone Operation** - Heavy-lift drones (50 hours, 24-month renewal)
- **Search & Rescue Operations** - SAR procedures (40 hours, 12-month renewal)
- **Emergency Response Coordinator** - FEMA response (32 hours, 24-month renewal)
- **Network Administration** - IT systems (40 hours, 36-month renewal)
- **Ambulance Operations** - Fleet operations (16 hours, 24-month renewal)
- **Safety Compliance Officer** - OSHA safety (24 hours, 12-month renewal)

#### Certification Delivery
Vendors can be linked to certifications they provide:
- Each training vendor has accreditation number/expiration
- Track instructor count and class size
- Monitor pass rates and class frequency
- Support multiple training locations

### 3. Equipment Management

#### Equipment Types
- Drone - Light Commercial
- Drone - Agricultural
- Two-Way Radio
- Ambulance Vehicle
- Computer/Server
- Safety Vest
- Uniforms
- Communication System

#### Equipment Inventory Features
- Serial number and model tracking
- Purchase cost and warranty tracking
- Maintenance schedule management
- Current location and status
- Vendor association for recalls/support
- Maintenance history logging

#### Equipment Capabilities
For each equipment item, track:
- Maximum distance and flight time
- Payload capacity
- Operating altitude
- Weather conditions required
- Certifications needed to operate

### 4. Drone Bay Management

#### Three Configured Bays

**Bay 1: Commercial Drones**
- Light commercial drones: 5 capacity
- Accessories: 20 capacity
- Location: Rear facility

**Bay 2: Agricultural Drones**
- Agricultural drones: 3 capacity
- Accessories: 15 capacity
- Location: Rear facility

**Bay 3: Mixed Operations**
- Light drones: 3 capacity
- Agricultural drones: 2 capacity
- Accessories: 10 capacity
- Location: Rear facility

#### Drone Bay Features
- Capacity tracking (current vs. available slots)
- Environmental controls
- Power sources and charging stations
- Security systems
- Maintenance areas
- Equipment maintenance zone
- Dispatch priority assignment

### 5. Operational Views

#### Vendor Directory View
Quick access to all active vendors:
```sql
SELECT * FROM procurement.vendor_directory_34452;
```

Shows:
- Vendor name and category
- City, state, zip
- Contact information
- Performance rating
- Active status

#### Available Drones View
Real-time drone inventory:
```sql
SELECT * FROM procurement.available_drones;
```

Shows:
- Drone name, model, serial
- Current bay location
- Operational status
- Capabilities list

#### Drone Bay Capacity View
Current capacity status:
```sql
SELECT * FROM procurement.drone_bay_capacity;
```

Shows:
- Bay name and status
- Current assignments
- Available slots
- Capacity summary

#### Certifications Due for Renewal
View all certifications by renewal frequency:
```sql
SELECT * FROM procurement.certifications_expiring_soon;
```

## Database Schema

### Tables (14 total)

1. **vendor_categories** - Types of vendors
2. **vendors** - Vendor master records
3. **vendor_services** - Specific services per vendor
4. **certifications** - Available certifications
5. **vendor_certifications** - Vendor certification delivery
6. **equipment_types** - Equipment classifications
7. **equipment_inventory** - Equipment master records
8. **equipment_capabilities** - What each equipment can do
9. **equipment_maintenance** - Maintenance history
10. **drone_bays** - Physical drone storage areas
11. **drone_bay_assignments** - Drones assigned to bays
12. **vendor_performance** - Performance tracking
13. **vendor_contracts** - Vendor agreements
14. **vendor_services** - Vendor service offerings

### Views (4 total)

1. **vendor_directory_34452** - All vendors in area
2. **available_drones** - Operational drone inventory
3. **drone_bay_capacity** - Capacity status
4. **certifications_expiring_soon** - Renewal tracking

### Functions (2 total)

1. **find_vendors_by_radius()** - Radius-based vendor search
2. **can_employee_perform_task()** - Job capability checking

## Installation

### Step 1: Create Schema
Run the main SQL file:
```bash
psql -U postgres -d hvo-eims -h localhost -f sql/030_01_procurement_vendor_certifications.sql
```

This creates:
- Procurement schema
- All 14 tables
- All indexes
- All views and functions
- Sample vendor data

### Step 2: Verify Installation
Run the verification script:
```bash
psql -U postgres -d hvo-eims -h localhost -f sql/030_02_verify_procurement.sql
```

This confirms:
- All tables exist and have data
- All views are accessible
- All functions are callable
- Data integrity is maintained

## Usage Examples

### Find Ambulance Service Vendors
```sql
SELECT * FROM procurement.find_vendors_by_radius('34452', 40, 'Ambulance%');
```

### Check Drone Availability
```sql
SELECT * FROM procurement.available_drones 
WHERE status = 'operational'
ORDER BY bay_name;
```

### View Bay Capacity
```sql
SELECT * FROM procurement.drone_bay_capacity 
WHERE status = 'operational';
```

### Add New Vendor
```sql
INSERT INTO procurement.vendors (
    vendor_name, category_id, street_address, city, state, zip_code,
    latitude, longitude, phone, email, contact_person
) VALUES (
    'New Service Provider', 3, '123 Main St', 'Ocala', 'FL', '34452',
    29.1878, -81.6347, '352-555-9999', 'contact@example.com', 'Contact Name'
);
```

### Track Equipment Maintenance
```sql
INSERT INTO procurement.equipment_maintenance (
    equipment_id, maintenance_date, maintenance_type, 
    description, vendor_id, cost
) VALUES (
    1, CURRENT_DATE, 'Annual Inspection',
    'Full system inspection and calibration', 5, 500.00
);
```

### Assign Drone to Bay
```sql
INSERT INTO procurement.drone_bay_assignments (bay_id, equipment_id, dispatch_priority)
VALUES (1, 5, 1);
```

## Integration Points

### With HR Module (Future)
- Employee certification verification
- Job capability matching
- Certification expiration alerts
- Training enrollment

### With Dispatch Module (Future)
- Equipment availability checking
- Crew qualification verification
- Optimal resource assignment

### With Billing Module (Future)
- Equipment usage tracking
- Maintenance cost allocation
- Vendor invoice management

## Business Rules

### Vendor Management
1. Vendors within 40-mile radius are priority
2. Performance ratings updated quarterly
3. Insurance and licenses must be current
4. Bonded vendors for high-value equipment

### Certification Requirements
1. Employees cannot work on equipment they're not certified for
2. Certifications renew at scheduled intervals
3. Expired certifications immediately disable access
4. Training records maintain complete audit trail

### Equipment Operations
1. Each drone assigned to specific bay
2. Bay capacity cannot be exceeded
3. Equipment status must be "operational" for dispatch
4. Maintenance scheduled based on usage
5. Environmental conditions monitored

### Drone Bay Management
1. Maximum 3 bays configured (rear facility)
2. Light and agricultural drones kept separate
3. Charging infrastructure available
4. Daily capacity verification

## Sample Data

The system comes pre-populated with:
- **14 sample vendors** in the Ocala/Marion County area (34452 zip code)
- **12 certification types** covering all major business operations
- **3 fully configured drone bays** with capacity settings
- **8 equipment types** for inventory classification

All sample data includes realistic contact information, licensing details, and performance metrics suitable for testing.

## Security & Compliance

- Geographic data stored with high precision (8 decimal places)
- Insurance tracking ensures vendor compliance
- Business license expiration monitoring
- Bonding requirements for critical vendors
- Performance metrics maintained for audit trails
- All historical records preserved
- Parameterized queries prevent SQL injection

## Operational Workflows

### Hiring a New Service Vendor
1. Search for vendors in your area: `find_vendors_by_radius('34452', 40, 'category')`
2. Review vendor details and performance ratings
3. Check insurance and licensing status
4. Verify certifications/accreditations
5. Review past performance metrics
6. Create contract record
7. Set up in system

### Dispatching a Drone
1. Check available drones: `SELECT * FROM procurement.available_drones`
2. Verify operator certifications with HR module (future)
3. Check equipment capabilities for job requirements
4. Assign from appropriate bay
5. Update bay assignment record
6. Dispatch with priority level

### Tracking Certifications
1. Monitor expiration dates (24-month typical)
2. Alert managers 60 days before expiration
3. Enroll employee in renewal training
4. Update record upon completion
5. Re-enable access in system

## Future Enhancements

- [ ] Real-time vendor availability checking
- [ ] Automated certification renewal scheduling
- [ ] GPS tracking for deployed equipment
- [ ] IoT sensor integration (battery, flight hours)
- [ ] Predictive maintenance alerts
- [ ] Vendor comparison and RFQ system
- [ ] Equipment depreciation tracking
- [ ] Return on investment calculations
- [ ] Compliance reporting dashboard
- [ ] Mobile app for field updates

## Technical Specifications

- **Database Engine**: PostgreSQL 18.4
- **Schema**: procurement
- **Total Objects**: 20+ (tables, views, functions, indexes)
- **Data Integrity**: Full referential integrity with constraints
- **Query Performance**: Indexed for rapid lookups
- **Scalability**: Designed for growth to 1000+ vendors

## Support & Troubleshooting

### Issue: Radius query returning no results
- Verify vendor has latitude/longitude set
- Check that zoom level is reasonable (40 miles)
- Confirm vendors are marked is_active = TRUE

### Issue: Equipment not showing in available drones
- Verify equipment_type contains "Drone"
- Check status = 'operational'
- Confirm bay assignment exists

### Issue: View not returning data
- Verify underlying tables have records
- Check foreign key relationships
- Run verification script

## Documentation Files

- `REQUIREMENTS_COMPLETE.md` - Full project requirements
- `VENDOR_MANAGEMENT_OPERATIONS.md` - Operational procedures
- `SQL_DEPLOYMENT_GUIDE.md` - Installation steps

---

**Module Status**: ✅ Ready for Deployment  
**Version**: 1.0  
**Last Updated**: 2026-07-21  
**Created By**: Project Atlas Development