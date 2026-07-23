#!/usr/bin/env python3
"""Setup employee self-service portal features"""

from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime, timedelta
import uuid

load_dotenv(Path.cwd() / '.env')
from db import execute, fetch_all, fetch_one

def setup_employee_portal():
    """Create tables for employee self-service portal"""
    
    print("\n╔════════════════════════════════════════════════════════════════╗")
    print("║     SETUP EMPLOYEE SELF-SERVICE PORTAL                        ║")
    print("╚════════════════════════════════════════════════════════════════╝\n")
    
    try:
        # 1. Create earnings/payroll table
        print("Creating earnings tracking table...")
        execute("""
            CREATE TABLE IF NOT EXISTS hr.employee_earnings (
                earnings_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
                employee_id uuid NOT NULL REFERENCES hr.employees(employee_id) ON DELETE CASCADE,
                pay_period_start date NOT NULL,
                pay_period_end date NOT NULL,
                regular_hours numeric(8,2) DEFAULT 0,
                overtime_hours numeric(8,2) DEFAULT 0,
                hourly_rate numeric(10,2) NOT NULL DEFAULT 0,
                overtime_rate numeric(10,2) NOT NULL DEFAULT 0,
                gross_pay numeric(12,2) DEFAULT 0,
                net_pay numeric(12,2) DEFAULT 0,
                pay_status varchar(50) DEFAULT 'pending',
                created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
                updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
                UNIQUE(employee_id, pay_period_start, pay_period_end)
            )
        """)
        print("  ✓ Created employee_earnings table")
        
        # 2. Create deductions table
        print("Creating deductions tracking table...")
        execute("""
            CREATE TABLE IF NOT EXISTS hr.employee_deductions (
                deduction_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
                earnings_id uuid NOT NULL REFERENCES hr.employee_earnings(earnings_id) ON DELETE CASCADE,
                deduction_type varchar(100) NOT NULL,
                description varchar(255),
                amount numeric(12,2) NOT NULL,
                created_at timestamptz NOT NULL DEFAULT clock_timestamp()
            )
        """)
        print("  ✓ Created employee_deductions table")
        
        # 3. Create certification alerts table
        print("Creating certification alerts table...")
        execute("""
            CREATE TABLE IF NOT EXISTS hr.certification_alerts (
                alert_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
                employee_id uuid NOT NULL REFERENCES hr.employees(employee_id) ON DELETE CASCADE,
                certification_id uuid,
                certification_name varchar(255) NOT NULL,
                expiration_date date NOT NULL,
                days_until_expiration int,
                alert_level varchar(50) DEFAULT 'warning',
                is_dismissed boolean DEFAULT false,
                dismissed_at timestamptz,
                dismissed_by uuid,
                created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
                updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
            )
        """)
        print("  ✓ Created certification_alerts table")
        
        # 4. Create employee shift view if needed
        print("Creating view for current shift status...")
        execute("""
            DROP VIEW IF EXISTS hr.vw_employee_current_shift CASCADE
        """)
        execute("""
            CREATE VIEW hr.vw_employee_current_shift AS
            SELECT 
                e.employee_id,
                e.employee_number,
                e.first_name,
                e.last_name,
                CASE WHEN ecs.is_clocked_in THEN 'CLOCKED IN' ELSE 'CLOCKED OUT' END as status,
                ecs.clock_in_at,
                CASE WHEN ecs.is_on_break THEN 'ON BREAK' ELSE 'WORKING' END as break_status,
                EXTRACT(EPOCH FROM (NOW() - ecs.clock_in_at)) / 3600 as hours_on_shift
            FROM hr.employees e
            LEFT JOIN hr.employee_clock_status ecs ON e.employee_id = ecs.employee_id
            WHERE e.employment_status = 'active' OR e.employment_status = 'ACTIVE'
        """)
        print("  ✓ Created employee_current_shift view")
        
        # 5. Create expiring certifications view
        print("Creating view for expiring certifications...")
        execute("""
            DROP VIEW IF EXISTS hr.vw_expiring_certifications CASCADE
        """)
        execute("""
            CREATE VIEW hr.vw_expiring_certifications AS
            SELECT 
                e.employee_id,
                e.employee_number,
                e.first_name,
                e.last_name,
                eq.qualification_id,
                q.qualification_name,
                eq.expiration_date,
                (eq.expiration_date - CURRENT_DATE) as days_remaining,
                CASE 
                    WHEN (eq.expiration_date - CURRENT_DATE) <= 7 THEN 'CRITICAL'
                    WHEN (eq.expiration_date - CURRENT_DATE) <= 30 THEN 'WARNING'
                    ELSE 'OK'
                END as alert_level
            FROM hr.employees e
            LEFT JOIN workforce.employee_qualifications eq ON e.employee_id = eq.employee_id
            LEFT JOIN workforce.qualification_catalog q ON eq.qualification_id = q.qualification_id
            WHERE (e.employment_status = 'active' OR e.employment_status = 'ACTIVE')
                AND eq.expiration_date IS NOT NULL
                AND eq.expiration_date > CURRENT_DATE
            ORDER BY eq.expiration_date ASC
        """)
        print("  ✓ Created expiring_certifications view")
        
        # 6. Create indexes for performance
        print("Creating performance indexes...")
        execute("""CREATE INDEX IF NOT EXISTS ix_employee_earnings_employee_id ON hr.employee_earnings(employee_id, pay_period_end DESC)""")
        execute("""CREATE INDEX IF NOT EXISTS ix_certification_alerts_employee_id ON hr.certification_alerts(employee_id, is_dismissed)""")
        execute("""CREATE INDEX IF NOT EXISTS ix_certification_alerts_expiration ON hr.certification_alerts(expiration_date)""")
        print("  ✓ Created performance indexes")
        
        print("\n✓ Employee self-service portal setup complete!\n")
        return True
        
    except Exception as e:
        print(f"\n✗ Error during setup: {str(e)}\n")
        return False

if __name__ == "__main__":
    setup_employee_portal()
