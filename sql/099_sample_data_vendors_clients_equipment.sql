-- ============================================================================
-- SAMPLE DATA: Vendors, Clients, Equipment
-- STATUS: SAMPLE - DO NOT USE FOR PRODUCTION
-- All records marked with notes = '[SAMPLE] DO NOT USE FOR PRODUCTION'
-- ============================================================================

BEGIN;

-- ============================================================================
-- SAMPLE VENDOR ORGANIZATIONS
-- ============================================================================
INSERT INTO hvo.organizations (organization_type, legal_name, display_name, phone, email, website,
    address_line1, city, state_province, postal_code, country_code, is_active)
VALUES
('vendor', 'Acme Ambulance Sales LLC',       'Acme Ambulance Sales',      '352-555-0101', 'sales@acmeamb.example.com',       'https://www.acmeamb.example.com',     '1200 Fleet Drive',        'Ocala',       'FL', '34471', 'US', TRUE),
('vendor', 'Lifeline Rehab Services Inc',    'Lifeline Ambulance Rehab',  '352-555-0102', 'service@lifelinerehab.example.com','https://www.lifelinerehab.example.com','4500 Commerce Way',      'Ocala',       'FL', '34472', 'US', TRUE),
('vendor', 'FreqTech Radio Solutions LLC',   'FreqTech Radio Solutions',  '352-555-0201', 'info@freqtech.example.com',        'https://www.freqtech.example.com',    '980 Signal Blvd',         'Ocala',       'FL', '34470', 'US', TRUE),
('vendor', 'SkyHawk Drone Systems Inc',      'SkyHawk Drone Systems',     '352-555-0301', 'sales@skyhawk.example.com',        'https://www.skyhawk.example.com',     '300 Airfield Road',       'Ocala',       'FL', '34474', 'US', TRUE),
('vendor', 'AgriAir Heavy Lift LLC',         'AgriAir Heavy Lift',        '352-555-0302', 'info@agriair.example.com',         'https://www.agriair.example.com',     '7200 Farm Road',          'Dunnellon',   'FL', '34431', 'US', TRUE),
('vendor', 'Central Florida Tech Supply',    'CF Tech Supply',            '352-555-0401', 'sales@cftech.example.com',         'https://www.cftech.example.com',      '1100 Commerce Park Dr',   'Ocala',       'FL', '34471', 'US', TRUE),
('vendor', 'Florida Aviation Academy LLC',   'Florida Aviation Academy',  '352-555-0501', 'enroll@flaacad.example.com',       'https://www.flaacad.example.com',     '50 Runway Circle',        'Ocala',       'FL', '34475', 'US', TRUE),
('vendor', 'SafeGuard Uniforms & Gear Inc',  'SafeGuard Uniforms',        '352-555-0601', 'orders@safeguard.example.com',     'https://www.safeguard.example.com',   '820 Industrial Way',      'Belleview',   'FL', '34420', 'US', TRUE)
ON CONFLICT (organization_type, legal_name) DO NOTHING;

-- ============================================================================
-- SAMPLE CLIENT ORGANIZATIONS
-- ============================================================================
INSERT INTO hvo.organizations (organization_type, legal_name, display_name, phone, email, website,
    address_line1, city, state_province, postal_code, country_code, is_active)
VALUES
('client', 'Marion County Emergency Services',    'Marion County EMS',         '352-555-1001', 'ops@marioncountyems.example.com',   'https://www.marioncounty.example.com', '110 NW 1st Ave',          'Ocala',       'FL', '34475', 'US', TRUE),
('client', 'Ocala Fire Rescue Department',        'Ocala Fire Rescue',         '352-555-1002', 'admin@ocalafirerescue.example.com', 'https://www.ocalafire.example.com',   '101 SE 2nd Place',        'Ocala',       'FL', '34471', 'US', TRUE),
('client', 'Withlacoochee Agricultural Co-op',   'Withlacoochee Ag Co-op',    '352-555-1003', 'info@withlagcoop.example.com',      'https://www.withlagcoop.example.com', '5400 County Road 39',     'Inverness',   'FL', '34450', 'US', TRUE),
('client', 'Central Florida Search & Rescue Inc','Central FL SAR',             '352-555-1004', 'dispatch@cfsar.example.com',        'https://www.cfsar.example.com',       '200 Rescue Lane',         'Wildwood',    'FL', '34785', 'US', TRUE),
('client', 'Sunshine State Realty Group LLC',    'Sunshine State Realty',     '352-555-1005', 'ops@sunshinestaterealty.example.com','https://www.sunshinestaterealty.example.com','3300 SW College Road','Ocala','FL', '34474', 'US', TRUE),
('client', 'Ocala National Forest Authority',    'Ocala National Forest',     '352-555-1006', 'ops@ocanatforest.example.com',      'https://www.ocanatforest.example.gov','17147 E SR 40',           'Silver Springs','FL','34488', 'US', TRUE)
ON CONFLICT (organization_type, legal_name) DO NOTHING;

-- ============================================================================
-- LINK ORGANIZATIONS TO HVO VENDORS TABLE
-- ============================================================================
INSERT INTO hvo.vendors (organization_id, vendor_code, status, service_categories, notes)
SELECT o.organization_id,
       'SAMP-V' || LPAD(ROW_NUMBER() OVER (ORDER BY o.legal_name)::text, 3, '0'),
       'active',
       CASE o.display_name
           WHEN 'Acme Ambulance Sales'      THEN ARRAY['Ambulance Sales','Emergency Vehicles']
           WHEN 'Lifeline Ambulance Rehab'  THEN ARRAY['Ambulance Rehab','Fleet Services']
           WHEN 'FreqTech Radio Solutions'  THEN ARRAY['Two-Way Radio','Installation','Repair']
           WHEN 'SkyHawk Drone Systems'     THEN ARRAY['Commercial Drones','Aerial Photography']
           WHEN 'AgriAir Heavy Lift'        THEN ARRAY['Agricultural Drones','Heavy Lift UAV']
           WHEN 'CF Tech Supply'            THEN ARRAY['Computers','Electronics','Networking']
           WHEN 'Florida Aviation Academy'  THEN ARRAY['FAA Certification','Pilot Training']
           WHEN 'SafeGuard Uniforms'        THEN ARRAY['Uniforms','Safety Vests','PPE']
           ELSE ARRAY['General Services']
       END,
       '[SAMPLE] DO NOT USE FOR PRODUCTION'
FROM hvo.organizations o
WHERE o.organization_type = 'vendor'
  AND o.legal_name IN (
    'Acme Ambulance Sales LLC', 'Lifeline Rehab Services Inc', 'FreqTech Radio Solutions LLC',
    'SkyHawk Drone Systems Inc', 'AgriAir Heavy Lift LLC', 'Central Florida Tech Supply',
    'Florida Aviation Academy LLC', 'SafeGuard Uniforms & Gear Inc'
  )
ON CONFLICT DO NOTHING;

-- ============================================================================
-- LINK ORGANIZATIONS TO HVO CLIENTS TABLE
-- ============================================================================
INSERT INTO hvo.clients (organization_id, client_code, status, notes)
SELECT o.organization_id,
       'SAMP-C' || LPAD(ROW_NUMBER() OVER (ORDER BY o.legal_name)::text, 3, '0'),
       'active',
       '[SAMPLE] DO NOT USE FOR PRODUCTION'
FROM hvo.organizations o
WHERE o.organization_type = 'client'
  AND o.legal_name IN (
    'Marion County Emergency Services', 'Ocala Fire Rescue Department',
    'Withlacoochee Agricultural Co-op', 'Central Florida Search & Rescue Inc',
    'Sunshine State Realty Group LLC', 'Ocala National Forest Authority'
  )
ON CONFLICT DO NOTHING;

-- ============================================================================
-- SAMPLE EQUIPMENT INVENTORY
-- ============================================================================
INSERT INTO procurement.equipment_inventory
    (equipment_type_id, equipment_name, model_number, serial_number, manufacturer,
     purchase_date, purchase_cost, vendor_id, warranty_expiration,
     maintenance_schedule, current_location, status, notes)
SELECT
    et.equipment_type_id,
    e.equipment_name, e.model_number, e.serial_number, e.manufacturer,
    e.purchase_date, e.purchase_cost,
    pv.vendor_id,
    e.warranty_expiration, e.maintenance_schedule, e.current_location,
    'operational',
    '[SAMPLE] DO NOT USE FOR PRODUCTION'
FROM (VALUES
    ('Drone - Light Commercial', 'DJI Mavic 3 Enterprise',    'MAV3E-001', 'SN-DJI-001001', 'DJI',    '2025-03-15'::date, 4500.00,  'SkyHawk Drone Systems', '2027-03-15'::date, 'Every 50 flight hours', 'Bay 1'),
    ('Drone - Light Commercial', 'DJI Mavic 3 Enterprise',    'MAV3E-001', 'SN-DJI-001002', 'DJI',    '2025-03-15'::date, 4500.00,  'SkyHawk Drone Systems', '2027-03-15'::date, 'Every 50 flight hours', 'Bay 1'),
    ('Drone - Agricultural',     'DJI Agras T40',             'T40-AGRS',  'SN-T40-002001', 'DJI',    '2025-06-01'::date, 18000.00, 'AgriAir Heavy Lift',    '2027-06-01'::date, 'After every 10 sprays', 'Bay 2'),
    ('Drone - Agricultural',     'XAG P100 Agricultural',     'P100-XAG',  'SN-XAG-003001', 'XAG',    '2025-07-01'::date, 22000.00, 'AgriAir Heavy Lift',    '2027-07-01'::date, 'Monthly inspection',   'Bay 2'),
    ('Two-Way Radio',            'Motorola APX 8000',         'APX8000-H', 'SN-MOT-004001', 'Motorola','2024-11-10'::date, 3200.00,  'FreqTech Radio Solutions','2026-11-10'::date,'Annual calibration',  'Unit 101'),
    ('Two-Way Radio',            'Motorola APX 8000',         'APX8000-H', 'SN-MOT-004002', 'Motorola','2024-11-10'::date, 3200.00,  'FreqTech Radio Solutions','2026-11-10'::date,'Annual calibration',  'Unit 102'),
    ('Two-Way Radio',            'Kenwood NX-5400',           'NX5400-K',  'SN-KEN-005001', 'Kenwood', '2025-01-20'::date, 1800.00,  'FreqTech Radio Solutions','2027-01-20'::date,'Annual calibration',  'Office'),
    ('Computer/Server',          'Dell OptiPlex 7090',        'OPX7090',   'SN-DEL-006001', 'Dell',    '2024-09-01'::date, 1200.00,  'CF Tech Supply',        '2027-09-01'::date, 'Annual maintenance',   'Main Office'),
    ('Computer/Server',          'Dell OptiPlex 7090',        'OPX7090',   'SN-DEL-006002', 'Dell',    '2024-09-01'::date, 1200.00,  'CF Tech Supply',        '2027-09-01'::date, 'Annual maintenance',   'Dispatch'),
    ('Safety Vest',              'ML Kishigo Class 3 Vest',   'ML-CLASS3', 'SN-MLK-007001', 'ML Kishigo','2026-01-05'::date, 45.00,  'SafeGuard Uniforms',    NULL,               'Inspect annually',     'Equipment Room'),
    ('Safety Vest',              'ML Kishigo Class 3 Vest',   'ML-CLASS3', 'SN-MLK-007002', 'ML Kishigo','2026-01-05'::date, 45.00,  'SafeGuard Uniforms',    NULL,               'Inspect annually',     'Equipment Room'),
    ('Ambulance Vehicle',        '2024 Ford F-450 Type I',    'F450-T1-24','SN-FRD-008001', 'Ford',    '2024-06-15'::date, 185000.00,'Acme Ambulance Sales',  '2027-06-15'::date, 'Every 3000 miles',     'Vehicle Bay')
) AS e(type_name, equipment_name, model_number, serial_number, manufacturer,
       purchase_date, purchase_cost, vendor_name, warranty_expiration,
       maintenance_schedule, current_location)
JOIN procurement.equipment_types et ON et.type_name = e.type_name
LEFT JOIN procurement.vendors pv ON pv.vendor_name = e.vendor_name
ON CONFLICT DO NOTHING;

COMMIT;

-- ============================================================================
-- VERIFY
-- ============================================================================
SELECT 'Vendors inserted' AS label, COUNT(*) AS count FROM hvo.vendors WHERE notes LIKE '%SAMPLE%'
UNION ALL
SELECT 'Clients inserted', COUNT(*) FROM hvo.clients WHERE notes LIKE '%SAMPLE%'
UNION ALL
SELECT 'Equipment inserted', COUNT(*) FROM procurement.equipment_inventory WHERE notes LIKE '%SAMPLE%';
