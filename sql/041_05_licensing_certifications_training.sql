BEGIN;

-- Create Certifications Table
CREATE TABLE IF NOT EXISTS training.certifications (
    certification_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    certification_name text NOT NULL UNIQUE,
    certification_code text NOT NULL UNIQUE,
    description text,
    issuing_body text,
    renewal_frequency_months integer,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- Create Licenses Table
CREATE TABLE IF NOT EXISTS training.licenses (
    license_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    license_name text NOT NULL UNIQUE,
    license_code text NOT NULL UNIQUE,
    description text,
    issuing_authority text,
    renewal_frequency_months integer,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- Create Business Types Table
CREATE TABLE IF NOT EXISTS operations.business_types (
    business_type_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    business_type_name text NOT NULL UNIQUE,
    description text,
    is_active boolean DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- Create Job Positions Table
CREATE TABLE IF NOT EXISTS hr.job_positions (
    position_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    position_name text NOT NULL UNIQUE,
    position_code text NOT NULL UNIQUE,
    description text,
    business_type_id uuid REFERENCES operations.business_types(business_type_id) ON DELETE SET NULL,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- Create Position Requirements Table (Many-to-Many)
CREATE TABLE IF NOT EXISTS hr.position_requirements (
    position_requirement_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    position_id uuid NOT NULL REFERENCES hr.job_positions(position_id) ON DELETE CASCADE,
    certification_id uuid REFERENCES training.certifications(certification_id) ON DELETE SET NULL,
    license_id uuid REFERENCES training.licenses(license_id) ON DELETE SET NULL,
    is_required boolean DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT at_least_one_requirement CHECK (
        (certification_id IS NOT NULL AND license_id IS NULL) OR
        (certification_id IS NULL AND license_id IS NOT NULL)
    )
);

-- Create Employee Licenses Table
CREATE TABLE IF NOT EXISTS hr.employee_licenses (
    employee_license_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    employee_id uuid NOT NULL REFERENCES workforce.employees(employee_id) ON DELETE CASCADE,
    license_id uuid NOT NULL REFERENCES training.licenses(license_id) ON DELETE CASCADE,
    license_number text NOT NULL,
    issue_date date,
    expiration_date date NOT NULL,
    issuing_authority text,
    notes text,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    UNIQUE(employee_id, license_id)
);

-- Create Employee Certifications Table
CREATE TABLE IF NOT EXISTS hr.employee_certifications (
    employee_certification_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    employee_id uuid NOT NULL REFERENCES workforce.employees(employee_id) ON DELETE CASCADE,
    certification_id uuid NOT NULL REFERENCES training.certifications(certification_id) ON DELETE CASCADE,
    certification_number text,
    issue_date date,
    expiration_date date NOT NULL,
    issuing_body text,
    notes text,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    UNIQUE(employee_id, certification_id)
);

-- Create Training Kits Table
CREATE TABLE IF NOT EXISTS training.training_kits (
    training_kit_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    kit_name text NOT NULL UNIQUE,
    position_id uuid NOT NULL REFERENCES hr.job_positions(position_id) ON DELETE CASCADE,
    description text,
    is_active boolean DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- Create Training Kit Items (Many-to-Many)
CREATE TABLE IF NOT EXISTS training.training_kit_items (
    training_kit_item_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    training_kit_id uuid NOT NULL REFERENCES training.training_kits(training_kit_id) ON DELETE CASCADE,
    certification_id uuid REFERENCES training.certifications(certification_id) ON DELETE SET NULL,
    license_id uuid REFERENCES training.licenses(license_id) ON DELETE SET NULL,
    order_sequence integer,
    is_prerequisite boolean DEFAULT false,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- Create Employee Training Progress Table
CREATE TABLE IF NOT EXISTS training.employee_training_progress (
    training_progress_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    employee_id uuid NOT NULL REFERENCES workforce.employees(employee_id) ON DELETE CASCADE,
    training_kit_id uuid NOT NULL REFERENCES training.training_kits(training_kit_id) ON DELETE CASCADE,
    training_kit_item_id uuid NOT NULL REFERENCES training.training_kit_items(training_kit_item_id) ON DELETE CASCADE,
    status text NOT NULL DEFAULT 'not_started' CHECK (status IN ('not_started', 'in_progress', 'completed', 'expired')),
    start_date date,
    completion_date date,
    notes text,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- Create Business Type Certifications/Licenses Table (What qualifications are needed for each business type)
CREATE TABLE IF NOT EXISTS operations.business_type_requirements (
    business_type_requirement_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    business_type_id uuid NOT NULL REFERENCES operations.business_types(business_type_id) ON DELETE CASCADE,
    certification_id uuid REFERENCES training.certifications(certification_id) ON DELETE SET NULL,
    license_id uuid REFERENCES training.licenses(license_id) ON DELETE SET NULL,
    is_required boolean DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT business_type_cert_or_license CHECK (
        (certification_id IS NOT NULL AND license_id IS NULL) OR
        (certification_id IS NULL AND license_id IS NOT NULL)
    )
);

-- Create Indexes
CREATE INDEX IF NOT EXISTS idx_employee_licenses_employee_id ON hr.employee_licenses(employee_id);
CREATE INDEX IF NOT EXISTS idx_employee_licenses_expiration ON hr.employee_licenses(expiration_date);
CREATE INDEX IF NOT EXISTS idx_employee_certifications_employee_id ON hr.employee_certifications(employee_id);
CREATE INDEX IF NOT EXISTS idx_employee_certifications_expiration ON hr.employee_certifications(expiration_date);
CREATE INDEX IF NOT EXISTS idx_position_requirements_position_id ON hr.position_requirements(position_id);
CREATE INDEX IF NOT EXISTS idx_training_progress_employee_id ON training.employee_training_progress(employee_id);
CREATE INDEX IF NOT EXISTS idx_training_progress_status ON training.employee_training_progress(status);
CREATE INDEX IF NOT EXISTS idx_business_type_requirements_business_type ON operations.business_type_requirements(business_type_id);

COMMIT;
