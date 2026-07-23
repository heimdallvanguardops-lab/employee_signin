-- Verify Licensing, Certifications, and Training Schema

SELECT 'Verifying Licensing & Certifications Schema...' as status;

-- Check if all tables exist
SELECT table_name FROM information_schema.tables 
WHERE table_schema IN ('training', 'hr', 'operations') 
ORDER BY table_name;

-- Check Certifications table
SELECT 'Certifications Table:' as check_point;
\d training.certifications

-- Check Licenses table
SELECT 'Licenses Table:' as check_point;
\d training.licenses

-- Check Business Types table
SELECT 'Business Types Table:' as check_point;
\d operations.business_types

-- Check Job Positions table
SELECT 'Job Positions Table:' as check_point;
\d hr.job_positions

-- Check Employee Licenses table
SELECT 'Employee Licenses Table:' as check_point;
\d hr.employee_licenses

-- Check Employee Certifications table
SELECT 'Employee Certifications Table:' as check_point;
\d hr.employee_certifications

-- Check Training Kits table
SELECT 'Training Kits Table:' as check_point;
\d training.training_kits

-- Verify all indexes
SELECT 'Indexes created:' as check_point;
SELECT indexname FROM pg_indexes 
WHERE schemaname IN ('training', 'hr', 'operations')
ORDER BY indexname;

SELECT 'Schema verification complete!' as status;
