#!/usr/bin/env python3
"""
Setup Document Management System
- Creates tables for HVO document numbering
- Creates approval workflow for Director of Operations
- Stores company branding configuration
"""
import os
from dotenv import load_dotenv
import psycopg

load_dotenv()

conn = psycopg.connect(os.getenv('ATLAS_DATABASE_URL'))
cur = conn.cursor()

print("Setting up HVO Document Management System...\n")

# Create schema if not exists
cur.execute("CREATE SCHEMA IF NOT EXISTS hvo_admin")

# 1. Company Branding Configuration Table
print("[1] Creating company branding table...")
cur.execute("""
CREATE TABLE IF NOT EXISTS hvo_admin.company_branding (
    branding_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_name TEXT NOT NULL DEFAULT 'Heimdall Vanguard Operations',
    logo_file_path TEXT NOT NULL DEFAULT 'images/heimdall-logo.png',
    logo_position TEXT NOT NULL DEFAULT 'top-left',
    classification_level TEXT NOT NULL DEFAULT 'STANDARD',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
)
""")
print("✓ Company branding table created")

# 2. Document Numbering Sequence Table
print("[2] Creating document numbering table...")
cur.execute("""
CREATE TABLE IF NOT EXISTS hvo_admin.document_numbering (
    numbering_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sequence_year INTEGER NOT NULL DEFAULT EXTRACT(YEAR FROM CURRENT_DATE),
    sequence_prefix TEXT NOT NULL DEFAULT 'HVO',
    current_sequence INTEGER NOT NULL DEFAULT 0,
    format_template TEXT NOT NULL DEFAULT '{PREFIX}-{YEAR}-{SEQUENCE}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(sequence_year, sequence_prefix)
)
""")
print("✓ Document numbering table created")

# 3. Documents/Messages Table with Classification and Approval
print("[3] Creating documents table with branding and approval tracking...")
cur.execute("""
CREATE TABLE IF NOT EXISTS hvo_admin.hvo_documents (
    document_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_number TEXT UNIQUE NOT NULL,
    document_type TEXT NOT NULL DEFAULT 'MESSAGE',
    sender_id UUID NOT NULL REFERENCES atlas_app.app_users(app_user_id),
    recipient_id UUID REFERENCES atlas_app.app_users(app_user_id),
    subject TEXT NOT NULL,
    content TEXT NOT NULL,
    classification_level TEXT NOT NULL DEFAULT 'STANDARD',
    include_logo BOOLEAN DEFAULT TRUE,
    needs_approval BOOLEAN DEFAULT FALSE,
    approval_status TEXT DEFAULT 'PENDING',
    approved_by UUID REFERENCES atlas_app.app_users(app_user_id),
    approval_notes TEXT,
    approved_at TIMESTAMP WITH TIME ZONE,
    print_count INTEGER DEFAULT 0,
    send_count INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    sent_at TIMESTAMP WITH TIME ZONE,
    printed_at TIMESTAMP WITH TIME ZONE,
    expires_at TIMESTAMP WITH TIME ZONE,
    archived BOOLEAN DEFAULT FALSE
)
""")
print("✓ Documents table created")

# 4. Document Audit Log Table
print("[4] Creating document audit log table...")
cur.execute("""
CREATE TABLE IF NOT EXISTS hvo_admin.document_audit_log (
    log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES hvo_admin.hvo_documents(document_id) ON DELETE CASCADE,
    action TEXT NOT NULL,
    actor_id UUID NOT NULL REFERENCES atlas_app.app_users(app_user_id),
    details JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
)
""")
print("✓ Document audit log table created")

# 5. Approval Queue Table
print("[5] Creating approval queue table...")
cur.execute("""
CREATE TABLE IF NOT EXISTS hvo_admin.approval_queue (
    queue_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES hvo_admin.hvo_documents(document_id) ON DELETE CASCADE,
    requested_by UUID NOT NULL REFERENCES atlas_app.app_users(app_user_id),
    assigned_to UUID NOT NULL REFERENCES atlas_app.app_users(app_user_id),
    status TEXT DEFAULT 'PENDING',
    priority TEXT DEFAULT 'NORMAL',
    requested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    deadline TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    rejection_reason TEXT
)
""")
print("✓ Approval queue table created")

# Insert default company branding
print("\n[6] Inserting default company branding...")
cur.execute("""
INSERT INTO hvo_admin.company_branding (company_name, logo_file_path, logo_position, classification_level)
VALUES ('Heimdall Vanguard Operations', 'images/heimdall-logo.png', 'top-left', 'STANDARD')
ON CONFLICT DO NOTHING
""")
print("✓ Default branding inserted")

# Insert initial document numbering sequence
print("[7] Initializing document numbering sequence...")
cur.execute("""
INSERT INTO hvo_admin.document_numbering (sequence_prefix, current_sequence, format_template)
VALUES ('HVO', 0, '{PREFIX}-{YEAR}-{SEQUENCE}')
ON CONFLICT (sequence_year, sequence_prefix) DO NOTHING
""")
print("✓ Document numbering initialized")

# Create indexes for performance
print("\n[8] Creating indexes...")
cur.execute("""
CREATE INDEX IF NOT EXISTS idx_documents_sender ON hvo_admin.hvo_documents(sender_id);
CREATE INDEX IF NOT EXISTS idx_documents_approval_status ON hvo_admin.hvo_documents(approval_status);
CREATE INDEX IF NOT EXISTS idx_documents_classification ON hvo_admin.hvo_documents(classification_level);
CREATE INDEX IF NOT EXISTS idx_documents_created ON hvo_admin.hvo_documents(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_approval_queue_assigned ON hvo_admin.approval_queue(assigned_to, status);
CREATE INDEX IF NOT EXISTS idx_audit_log_document ON hvo_admin.document_audit_log(document_id);
""")
print("✓ Indexes created")

conn.commit()

print("\n" + "="*80)
print("HVO DOCUMENT MANAGEMENT SYSTEM SETUP COMPLETE")
print("="*80)
print("\nTables created:")
print("  - hvo_admin.company_branding: Store company logo and configuration")
print("  - hvo_admin.document_numbering: Auto-generate document numbers")
print("  - hvo_admin.hvo_documents: Store all messages/documents with classification")
print("  - hvo_admin.document_audit_log: Track all document actions")
print("  - hvo_admin.approval_queue: Manage Director approval workflow")
print("\n")

cur.close()
conn.close()
