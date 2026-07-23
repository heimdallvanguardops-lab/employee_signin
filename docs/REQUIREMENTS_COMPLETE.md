# Project Atlas - Complete Requirements Document

## Executive Summary

Project Atlas is an enterprise operational management system for HVO (Heimdall Vanguard Operations). It manages:
- Employee workforce and certifications
- Fleet and asset tracking
- Drone/aircraft operations
- Dispatch and mission planning
- Billing and accounting
- Compliance and regulations

## System Architecture

```
Project_Atlas/
├── database/           # PostgreSQL schemas and migrations
│   ├── sql/           # SQL installation scripts
│   └── migrations/    # Version control for schema changes
├── backend/           # Python Flask API
│   ├── routes/        # API endpoints
│   ├── models/        # Data models
│   ├── services/      # Business logic
│   └── auth/          # Authentication & authorization
├── frontend/          # Web UI
│   ├── admin/         # Administrator panel
│   ├── dispatch/      # Dispatch operations
│   ├── fleet/         # Fleet management
│   ├── employee/      # Employee portal
│   └── client/        # Client interface
├── docs/              # Documentation
├── uploads/           # User uploads (conversations, files)
└── tests/             # Test suite
```

## Modules

### Module 020: Fleet Asset Management
**Status:** Implemented  
**Features:**
- Current location tracking
- Custody and assignment tracking
- Transfer history
- Maintenance status
- Registration & insurance tracking
- Vehicle readiness status

### Module 024: Accounting & Billing
**Status:** Implemented  
**Features:**
- Invoice generation
- Payment tracking
- Billing by job/mission
- Cost reporting

### Module 041: Web Portal Foundation
**Status:** Implemented  
**Features:**
- User authentication
- Dashboard
- Clock in/out
- Employee records view
- Client management
- Vendor management
- Dispatch board
- Fleet overview
- Drone management

### Module 041-Extended: ChatGPT Conversations
**Status:** Implemented  
**Features:**
- Import ChatGPT conversation exports
- Organize conversations into projects
- Full message history preservation
- Search and browse conversations

### Module 041-Extended: Licensing & Certifications
**Status:** In Development  
**Features:**
- Certification management
- License tracking
- Employee qualification tracking
- Position-based requirements
- Training kits
- Compliance monitoring

## Data Model Overview

### Workforce Management (Schema: `workforce`)
- **employees** - Employee records with hire date, status, etc.
- **employee_licenses** - Employee license tracking (license #, expiration)
- **employee_certifications** - Employee certification tracking
- **position_requirements** - What qualifications each position needs

### Operations Management (Schema: `operations`)
- **business_types** - Types of operations (Drone Ops, SAR, etc.)
- **business_type_requirements** - Qualifications needed per business type
- **dispatch_jobs** - Scheduled missions/jobs

### Fleet Management (Schema: `fleet`)
- **vehicles** - Physical assets (vehicles, drones, equipment)
- **vehicle_assignments** - Current custody/location tracking
- **maintenance_records** - Service history
- **registration_records** - Regulatory compliance

### Training & Development (Schema: `training`)
- **certifications** - Available certifications
- **licenses** - Available licenses
- **training_kits** - Structured training programs
- **training_kit_items** - Items in each kit
- **employee_training_progress** - Progress tracking

### Client Management (Schema: `crm`)
- **clients** - Customer organizations
- **vendors** - Service providers

### Financial Management (Schema: `finance`)
- **invoices** - Billing records
- **payments** - Payment tracking

### Application Management (Schema: `atlas_app`)
- **app_users** - System users and authentication
- **clock_events** - Employee time tracking

## Key Features

### 1. Workforce Management
- Employee profiles with complete qualification history
- License and certification tracking with expiration alerts
- Position-based requirement matching
- Training kit assignment and progress tracking

### 2. Fleet Operations
- Real-time asset location and custody tracking
- Maintenance and compliance tracking
- Vehicle readiness status
- Loadout management (what equipment is in each vehicle)

### 3. Dispatch & Scheduling
- Mission/job creation and assignment
- Employee matching based on qualifications
- Real-time status updates
- Efficient crew assignment (e.g., 4-hour drone flight needs only operator, no spotter)

### 4. Compliance & Audit
- Automatic expiration alerts for licenses/certifications
- Compliance reporting
- Complete audit trail of all changes
- Regulatory requirement tracking

### 5. Financial Management
- Job-based billing
- Invoice generation and tracking
- Payment reconciliation
- Cost reporting by department/business type

### 6. Conversation Management
- Import ChatGPT conversations for reference/training
- Organize conversations by project
- Search and browse historical conversations
- Team knowledge base

## API Endpoints

### Authentication
- `POST /login` - User login
- `POST /logout` - User logout
- `GET /` - Dashboard (requires authentication)

### Conversations
- `GET /conversations` - List all conversations
- `GET /conversations/<id>` - View conversation detail
- `GET /conversations/import` - Import form
- `POST /conversations/import` - Process uploads
- `POST /api/import-status` - Get import statistics

### Projects
- `GET /projects` - List projects
- `GET /projects/create` - Create form
- `POST /projects/create` - Create project
- `GET /projects/<id>` - Project detail

### Fleet Management
- `GET /fleet` - Vehicle inventory
- `GET /fleet/<id>` - Vehicle detail
- `POST /fleet/<id>/assign` - Assign custody

### Dispatch
- `GET /dispatch` - Dispatch board
- `POST /dispatch/job` - Create new job
- `POST /dispatch/assign` - Assign employee to job

### Employees
- `GET /employees` - Employee directory
- `GET /employees/<id>` - Employee detail
- `POST /employees/<id>/license` - Add license
- `POST /employees/<id>/certification` - Add certification

### Clock In/Out
- `GET /clock` - Clock status
- `POST /clock` - Clock in/out event

## Database Installation Order

1. **Foundation (Module 041)**
   - 041_01_atlas_web_portal_foundation.sql
   - 041_02_verify_atlas_web_portal_foundation.sql

2. **Conversations (Module 041-Extended)**
   - 041_03_chatgpt_conversations_schema.sql
   - 041_04_verify_chatgpt_schema.sql

3. **Licensing & Certifications (Module 041-Extended)**
   - 041_05_licensing_certifications_training.sql
   - 041_06_verify_licensing_schema.sql
   - 041_07_sample_data_licensing.sql

4. **Fleet Management (Module 020)**
   - 020_01_Enterprise_Fleet_Asset_Mission_Readiness.sql
   - 020_02_Verify_Enterprise_Fleet_Asset_Mission_Readiness.sql

5. **Financial Management (Module 024)**
   - 024_01_Accounting_Billing_CORRECTED.sql
   - 024_02_Verify_Accounting_Billing.sql

## Technology Stack

### Database
- **PostgreSQL 18.4** - Primary data store
- **pgAdmin 4** - Database administration

### Backend
- **Python 3.14** - Server runtime
- **Flask 3.1.1** - Web framework
- **psycopg 3.2.13** - PostgreSQL driver
- **Werkzeug 3.1.3** - WSGI toolkit
- **waitress 3.0.2** - WSGI server

### Frontend
- **HTML/CSS/JavaScript** - Web UI
- **Flask Templates** - Server-side rendering

### Environment
- **Windows Server** - Production environment
- **VS Code** - Development environment

## Security Features

- ✅ Password hashing (werkzeug)
- ✅ SQL injection prevention (parameterized queries)
- ✅ Session management
- ✅ User authentication required
- ✅ File upload validation
- ✅ Access control per role

## Future Roadmap

### Phase 1 (Current)
- ✅ Web portal foundation
- ✅ Conversation management
- 🔄 Licensing & certifications

### Phase 2
- [ ] VR training integration
- [ ] Mobile app
- [ ] Advanced reporting dashboard
- [ ] Real-time telemetry from drones

### Phase 3
- [ ] AI-powered scheduling optimization
- [ ] Predictive maintenance
- [ ] Integration with external APIs
- [ ] Video analytics

### Phase 4
- [ ] Machine learning models
- [ ] Autonomous mission planning
- [ ] Advanced compliance automation

## Contact & Support

For technical documentation, see individual module documentation files in `/docs/`.

---

**Last Updated:** 2026-07-21  
**Status:** Active Development  
**Version:** 0.4.1
