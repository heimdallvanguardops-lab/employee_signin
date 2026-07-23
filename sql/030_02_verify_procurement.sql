-- ============================================================================
-- PROJECT ATLAS: VENDOR & PROCUREMENT VERIFICATION SCRIPT
-- Module 030: Verification & Testing
-- ============================================================================
-- Purpose: Verify all tables, views, and functions are working correctly
-- Run after executing: 030_01_procurement_vendor_certifications.sql
-- ============================================================================

-- ============================================================================
-- VERIFY SCHEMA
-- ============================================================================
SELECT 'SCHEMA VERIFICATION' AS verification_type;
SELECT schema_name FROM information_schema.schemata 
WHERE schema_name = 'procurement';


-- ============================================================================
-- VERIFY TABLES
-- ============================================================================
SELECT 'TABLE VERIFICATION' AS verification_type;
SELECT table_name, table_rows 
FROM information_schema.tables 
WHERE table_schema = 'procurement' 
ORDER BY table_name;


-- ============================================================================
-- VERIFY TABLE COUNTS
-- ============================================================================
SELECT 'Vendor Categories' AS table_name, COUNT(*) AS row_count 
FROM procurement.vendor_categories
UNION ALL
SELECT 'Vendors', COUNT(*) FROM procurement.vendors
UNION ALL
SELECT 'Certifications', COUNT(*) FROM procurement.certifications
UNION ALL
SELECT 'Drone Bays', COUNT(*) FROM procurement.drone_bays
UNION ALL
SELECT 'Equipment Types', COUNT(*) FROM procurement.equipment_types
ORDER BY table_name;


-- ============================================================================
-- VERIFY SAMPLE DATA - VENDORS BY CATEGORY
-- ============================================================================
SELECT 'VENDOR DISTRIBUTION' AS verification_type;
SELECT 
    vc.category_name,
    COUNT(v.vendor_id) AS vendor_count
FROM procurement.vendor_categories vc
LEFT JOIN procurement.vendors v ON vc.category_id = v.category_id
GROUP BY vc.category_name
ORDER BY vendor_count DESC;


-- ============================================================================
-- VERIFY CERTIFICATIONS
-- ============================================================================
SELECT 'CERTIFICATIONS LOADED' AS verification_type;
SELECT 
    certification_id,
    certification_name,
    certification_code,
    issuing_authority,
    renewal_frequency_months,
    duration_hours,
    is_mandatory
FROM procurement.certifications
ORDER BY certification_id;


-- ============================================================================
-- VERIFY DRONE BAYS
-- ============================================================================
SELECT 'DRONE BAYS CONFIGURED' AS verification_type;
SELECT 
    bay_id,
    bay_name,
    location_description,
    capacity_light_drones,
    capacity_agricultural_drones,
    charging_stations,
    status
FROM procurement.drone_bays
ORDER BY bay_id;


-- ============================================================================
-- VERIFY VIEWS EXIST
-- ============================================================================
SELECT 'VIEWS VERIFICATION' AS verification_type;
SELECT view_name 
FROM information_schema.views 
WHERE table_schema = 'procurement'
ORDER BY view_name;


-- ============================================================================
-- TEST VIEW: Vendor Directory
-- ============================================================================
SELECT 'VENDOR DIRECTORY SAMPLE' AS test_type;
SELECT TOP 5
    vendor_id,
    vendor_name,
    category_name,
    city,
    phone,
    performance_rating,
    is_active
FROM procurement.vendor_directory_34452
ORDER BY category_name;


-- ============================================================================
-- TEST VIEW: Drone Bay Capacity
-- ============================================================================
SELECT 'DRONE BAY CAPACITY STATUS' AS test_type;
SELECT 
    bay_name,
    capacity_light_drones,
    capacity_agricultural_drones,
    light_drones_available,
    ag_drones_available,
    status
FROM procurement.drone_bay_capacity;


-- ============================================================================
-- VERIFY FUNCTIONS EXIST
-- ============================================================================
SELECT 'FUNCTIONS VERIFICATION' AS verification_type;
SELECT routine_name, routine_type
FROM information_schema.routines
WHERE routine_schema = 'procurement'
ORDER BY routine_name;


-- ============================================================================
-- VERIFY INDEXES
-- ============================================================================
SELECT 'INDEXES CREATED' AS verification_type;
SELECT indexname
FROM pg_indexes
WHERE schemaname = 'procurement'
ORDER BY indexname;


-- ============================================================================
-- DATA INTEGRITY CHECKS
-- ============================================================================
SELECT 'DATA INTEGRITY CHECK' AS check_type;

-- Check for vendors without categories
SELECT COUNT(*) AS vendors_without_category
FROM procurement.vendors
WHERE category_id IS NULL;

-- Check for orphaned vendor services
SELECT COUNT(*) AS orphaned_services
FROM procurement.vendor_services
WHERE vendor_id NOT IN (SELECT vendor_id FROM procurement.vendors);

-- Check for invalid contract dates
SELECT COUNT(*) AS invalid_contracts
FROM procurement.vendor_contracts
WHERE end_date < start_date;


-- ============================================================================
-- SUMMARY REPORT
-- ============================================================================
SELECT 
    'PROCUREMENT MODULE - IMPLEMENTATION SUMMARY' AS report_title,
    (SELECT COUNT(*) FROM procurement.vendors) AS total_vendors,
    (SELECT COUNT(*) FROM procurement.certifications) AS total_certifications,
    (SELECT COUNT(*) FROM procurement.equipment_inventory) AS total_equipment,
    (SELECT COUNT(*) FROM procurement.drone_bays) AS total_drone_bays,
    (SELECT COUNT(*) FROM procurement.vendor_categories) AS total_vendor_categories,
    (SELECT COUNT(*) FROM procurement.equipment_types) AS total_equipment_types;


-- ============================================================================
-- END OF VERIFICATION
-- ============================================================================
-- All tables, views, and functions should be accessible
-- Sample data has been populated for testing
-- The system is ready for operational use
-- ============================================================================