BEGIN;

-- ============================================================================
-- Sample Data: Certifications
-- ============================================================================
INSERT INTO training.certifications (certification_name, certification_code, description, issuing_body, renewal_frequency_months)
VALUES
    ('Part 107 Drone Operator', 'CERT-107', 'FAA Part 107 certification for small UAS operations', 'FAA', 24),
    ('Advanced Drone Pilot', 'CERT-ADV-107', 'Advanced certification for complex drone missions', 'FAA', 24),
    ('First Aid/CPR', 'CERT-FAC', 'Basic First Aid and CPR Certification', 'American Red Cross', 24),
    ('HAZMAT Awareness', 'CERT-HAZ', 'Hazardous Materials Awareness Training', 'DOT', 12),
    ('Flight Operations', 'CERT-FOP', 'General Flight Operations Safety', 'FAA', 24),
    ('Emergency Response', 'CERT-ERS', 'Emergency Response and Safety Procedures', 'NFPA', 12)
ON CONFLICT DO NOTHING;

-- ============================================================================
-- Sample Data: Licenses
-- ============================================================================
INSERT INTO training.licenses (license_name, license_code, description, issuing_authority, renewal_frequency_months)
VALUES
    ('Commercial Pilot License (CPL)', 'LIC-CPL', 'Commercial Pilot License for manned aircraft', 'FAA', 24),
    ('Instrument Rating', 'LIC-IR', 'Instrument Flight Rating', 'FAA', 24),
    ('Drone Operator License', 'LIC-DRONE', 'Commercial drone operator license', 'FAA', 24),
    ('Drivers License - Class C', 'LIC-DL-C', 'Standard automobile drivers license', 'State DMV', 60),
    ('Drivers License - Commercial', 'LIC-CDL', 'Commercial Drivers License', 'State DMV', 60),
    ('Security Clearance', 'LIC-SEC', 'Federal Security Clearance', 'DOD', 60)
ON CONFLICT DO NOTHING;

-- ============================================================================
-- Sample Data: Business Types
-- ============================================================================
INSERT INTO operations.business_types (business_type_name, description, is_active)
VALUES
    ('Drone Operations', 'Small UAS / Drone flight operations', true),
    ('Search and Rescue', 'Search and Rescue missions', true),
    ('Aerial Photography', 'Aerial imaging and photography services', true),
    ('Cargo Transport', 'Cargo and supply transport operations', true),
    ('Surveillance', 'Surveillance and monitoring operations', true),
    ('Emergency Response', 'Emergency response and disaster relief', true),
    ('Training', 'Employee training and certification', true)
ON CONFLICT DO NOTHING;

-- ============================================================================
-- Sample Data: Job Positions
-- ============================================================================
INSERT INTO hr.job_positions (position_name, position_code, description, business_type_id)
SELECT 'Drone Operator', 'POS-DRONE-OP', 'Operates unmanned aerial vehicles', business_type_id 
FROM operations.business_types WHERE business_type_name = 'Drone Operations' LIMIT 1
ON CONFLICT DO NOTHING;

INSERT INTO hr.job_positions (position_name, position_code, description, business_type_id)
SELECT 'Pilot - Commercial', 'POS-PILOT-COM', 'Operates manned aircraft for commercial purposes', business_type_id 
FROM operations.business_types WHERE business_type_name = 'Cargo Transport' LIMIT 1
ON CONFLICT DO NOTHING;

INSERT INTO hr.job_positions (position_name, position_code, description, business_type_id)
SELECT 'SAR Technician', 'POS-SAR-TECH', 'Search and Rescue field technician', business_type_id 
FROM operations.business_types WHERE business_type_name = 'Search and Rescue' LIMIT 1
ON CONFLICT DO NOTHING;

INSERT INTO hr.job_positions (position_name, position_code, description, business_type_id)
SELECT 'Spotter', 'POS-SPOTTER', 'Ground support and spotting for drone operations', business_type_id 
FROM operations.business_types WHERE business_type_name = 'Drone Operations' LIMIT 1
ON CONFLICT DO NOTHING;

-- ============================================================================
-- Sample Data: Position Requirements
-- ============================================================================
-- Drone Operator requires Part 107 and Drone License
INSERT INTO hr.position_requirements (position_id, certification_id, license_id, is_required)
SELECT p.position_id, c.certification_id, NULL, true
FROM hr.job_positions p
JOIN training.certifications c ON c.certification_code = 'CERT-107'
WHERE p.position_code = 'POS-DRONE-OP'
ON CONFLICT DO NOTHING;

INSERT INTO hr.position_requirements (position_id, certification_id, license_id, is_required)
SELECT p.position_id, NULL, l.license_id, true
FROM hr.job_positions p
JOIN training.licenses l ON l.license_code = 'LIC-DRONE'
WHERE p.position_code = 'POS-DRONE-OP'
ON CONFLICT DO NOTHING;

-- Commercial Pilot requires CPL and Instrument Rating
INSERT INTO hr.position_requirements (position_id, certification_id, license_id, is_required)
SELECT p.position_id, NULL, l.license_id, true
FROM hr.job_positions p
JOIN training.licenses l ON l.license_code = 'LIC-CPL'
WHERE p.position_code = 'POS-PILOT-COM'
ON CONFLICT DO NOTHING;

-- SAR Technician requires First Aid/CPR and Emergency Response cert
INSERT INTO hr.position_requirements (position_id, certification_id, license_id, is_required)
SELECT p.position_id, c.certification_id, NULL, true
FROM hr.job_positions p
JOIN training.certifications c ON c.certification_code = 'CERT-FAC'
WHERE p.position_code = 'POS-SAR-TECH'
ON CONFLICT DO NOTHING;

-- ============================================================================
-- Sample Data: Business Type Requirements
-- ============================================================================
-- Drone Operations business requires Part 107 cert
INSERT INTO operations.business_type_requirements (business_type_id, certification_id, license_id, is_required)
SELECT bt.business_type_id, c.certification_id, NULL, true
FROM operations.business_types bt
JOIN training.certifications c ON c.certification_code = 'CERT-107'
WHERE bt.business_type_name = 'Drone Operations'
ON CONFLICT DO NOTHING;

-- Emergency Response requires First Aid/CPR and Emergency Response cert
INSERT INTO operations.business_type_requirements (business_type_id, certification_id, license_id, is_required)
SELECT bt.business_type_id, c.certification_id, NULL, true
FROM operations.business_types bt
JOIN training.certifications c ON c.certification_code = 'CERT-FAC'
WHERE bt.business_type_name = 'Emergency Response'
ON CONFLICT DO NOTHING;

-- ============================================================================
-- Sample Data: Training Kits
-- ============================================================================
INSERT INTO training.training_kits (kit_name, position_id, description, is_active)
SELECT 'Drone Operator Starter Kit', p.position_id, 'Complete training program for new drone operators', true
FROM hr.job_positions p WHERE p.position_code = 'POS-DRONE-OP' LIMIT 1
ON CONFLICT DO NOTHING;

INSERT INTO training.training_kits (kit_name, position_id, description, is_active)
SELECT 'Commercial Pilot Training', p.position_id, 'Full commercial pilot certification training', true
FROM hr.job_positions p WHERE p.position_code = 'POS-PILOT-COM' LIMIT 1
ON CONFLICT DO NOTHING;

INSERT INTO training.training_kits (kit_name, position_id, description, is_active)
SELECT 'SAR Technician Onboarding', p.position_id, 'Search and Rescue technician training program', true
FROM hr.job_positions p WHERE p.position_code = 'POS-SAR-TECH' LIMIT 1
ON CONFLICT DO NOTHING;

-- ============================================================================
-- Print Summary
-- ============================================================================
SELECT 'Sample Data Summary:' as summary;
SELECT COUNT(*) as certifications_added FROM training.certifications;
SELECT COUNT(*) as licenses_added FROM training.licenses;
SELECT COUNT(*) as business_types_added FROM operations.business_types;
SELECT COUNT(*) as positions_added FROM hr.job_positions;
SELECT COUNT(*) as training_kits_added FROM training.training_kits;

COMMIT;
