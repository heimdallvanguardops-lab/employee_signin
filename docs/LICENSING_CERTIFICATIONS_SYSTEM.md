# Project Atlas - Licensing & Certifications System

## Overview

The Licensing & Certifications system manages all employee qualifications, licenses, and certifications required for Project Atlas operations.

## Core Components

### 1. **Certifications**
Professional certifications required for specific roles:
- Part 107 Drone Operator (FAA)
- First Aid/CPR
- HAZMAT Awareness
- Flight Operations
- Emergency Response

### 2. **Licenses**
Official licenses issued by authorities:
- Commercial Pilot License
- Drone Operator License
- Driver's License (Class C & Commercial)
- Security Clearance

### 3. **Business Types**
Different operational areas that require specific qualifications:
- Drone Operations
- Search and Rescue
- Aerial Photography
- Cargo Transport
- Surveillance
- Emergency Response
- Training

### 4. **Job Positions**
Specific job roles requiring defined certifications/licenses:
- Drone Operator
- Commercial Pilot
- SAR Technician
- Spotter
- (More as defined)

### 5. **Position Requirements**
Maps which certifications/licenses are required for each position.

### 6. **Training Kits**
Structured training programs for onboarding employees into positions:
- Drone Operator Starter Kit
- Commercial Pilot Training
- SAR Technician Onboarding

## Key Features

### Employee License Management
- Track license number and expiration dates
- Store issuing authority information
- Monitor expiration status for HR
- Support for multiple licenses per employee

### Employee Certification Management
- Track certification status and expiration
- Maintain certification history
- Link certifications to positions
- Support renewal reminders

### Position-Based Requirements
- Define what certifications/licenses each position needs
- Mark requirements as mandatory or optional
- Link positions to business types
- Streamline hiring process

### Workforce Readiness
When dispatching employees:
- Check employee's qualifying certifications/licenses
- Match available employees to job requirements
- Example: Simple 4-hour drone flight needs only operator (no spotter required)

### Training Progress Tracking
- Monitor employee progress through training kits
- Track completion dates
- Identify missing prerequisites
- Plan future training needs

## Database Schema

### Tables Created

1. **training.certifications** - Certification definitions
2. **training.licenses** - License definitions
3. **operations.business_types** - Business operation types
4. **hr.job_positions** - Job position definitions
5. **hr.position_requirements** - Requirements for each position
6. **hr.employee_licenses** - Employee license records
7. **hr.employee_certifications** - Employee certification records
8. **training.training_kits** - Training program definitions
9. **training.training_kit_items** - Items in each training kit
10. **operations.business_type_requirements** - Requirements per business type
11. **training.employee_training_progress** - Employee training status

## Usage Flow

### For Hiring
1. Administrator selects business types company provides
2. System shows positions needed for those business types
3. System displays required certifications/licenses for each position
4. HR creates job postings with these qualifications

### For Onboarding
1. New employee enrolled in appropriate training kit
2. Training kit has sequence of certifications/licenses to complete
3. System tracks progress and completion
4. Once complete, employee is qualified for position

### For Dispatch
1. Dispatcher checks job requirements
2. System shows available employees with required qualifications
3. Only qualified employees shown as available
4. Dispatcher assigns without over-staffing

### For HR Compliance
1. System tracks all employee licenses/certifications
2. Automatic alerts for expiring credentials
3. Renewal tracking and scheduling
4. Audit trail of all qualifications

## Installation

Three SQL files are provided:

1. **041_05_licensing_certifications_training.sql** - Main schema
2. **041_06_verify_licensing_schema.sql** - Verification script
3. **041_07_sample_data_licensing.sql** - Sample data for testing

Run in order:
```bash
psql -U postgres -d hvo-eims -h localhost -f 041_05_licensing_certifications_training.sql
psql -U postgres -d hvo-eims -h localhost -f 041_07_sample_data_licensing.sql
psql -U postgres -d hvo-eims -h localhost -f 041_06_verify_licensing_schema.sql
```

## Future Enhancements

- [ ] Integration with training provider APIs
- [ ] Automatic certification renewal scheduling
- [ ] Employee portal for uploading certifications
- [ ] Compliance reporting dashboard
- [ ] Cost tracking for certifications
- [ ] Certification expiration alerts/notifications
- [ ] Integration with payroll (certification bonuses)
