#!/usr/bin/env python3
"""Setup internal messaging system"""

from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path.cwd() / '.env')
from db import execute, fetch_all

def setup_messaging():
    """Create messaging tables"""
    try:
        # Create conversations table
        execute("""
            CREATE TABLE IF NOT EXISTS hvo.messages_conversations (
                conversation_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
                is_direct_message boolean DEFAULT true,
                conversation_name varchar(255),
                created_by uuid NOT NULL REFERENCES atlas_app.app_users(app_user_id),
                created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
                updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
            )
        """)
        print("✓ Created messages_conversations table")
        
        # Create conversation participants table
        execute("""
            CREATE TABLE IF NOT EXISTS hvo.conversation_participants (
                participant_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
                conversation_id uuid NOT NULL REFERENCES hvo.messages_conversations(conversation_id) ON DELETE CASCADE,
                app_user_id uuid NOT NULL REFERENCES atlas_app.app_users(app_user_id) ON DELETE CASCADE,
                joined_at timestamptz NOT NULL DEFAULT clock_timestamp(),
                UNIQUE(conversation_id, app_user_id)
            )
        """)
        print("✓ Created conversation_participants table")
        
        # Create messages table
        execute("""
            CREATE TABLE IF NOT EXISTS hvo.messages (
                message_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
                conversation_id uuid NOT NULL REFERENCES hvo.messages_conversations(conversation_id) ON DELETE CASCADE,
                sender_id uuid NOT NULL REFERENCES atlas_app.app_users(app_user_id),
                message_text text NOT NULL,
                created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
                updated_at timestamptz DEFAULT NULL,
                is_edited boolean DEFAULT false
            )
        """)
        print("✓ Created messages table")
        
        # Create message read receipts table
        execute("""
            CREATE TABLE IF NOT EXISTS hvo.message_read_receipts (
                receipt_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
                message_id uuid NOT NULL REFERENCES hvo.messages(message_id) ON DELETE CASCADE,
                reader_id uuid NOT NULL REFERENCES atlas_app.app_users(app_user_id) ON DELETE CASCADE,
                read_at timestamptz NOT NULL DEFAULT clock_timestamp(),
                UNIQUE(message_id, reader_id)
            )
        """)
        print("✓ Created message_read_receipts table")
        
        # Create indexes for performance
        execute("""
            CREATE INDEX IF NOT EXISTS ix_messages_conversation_created 
            ON hvo.messages(conversation_id, created_at DESC)
        """)
        print("✓ Created index on messages")
        
        execute("""
            CREATE INDEX IF NOT EXISTS ix_participants_conversation 
            ON hvo.conversation_participants(conversation_id)
        """)
        print("✓ Created index on participants")
        
        execute("""
            CREATE INDEX IF NOT EXISTS ix_participants_user 
            ON hvo.conversation_participants(app_user_id)
        """)
        print("✓ Created index on user participants")
        
        execute("""
            CREATE INDEX IF NOT EXISTS ix_read_receipts_message 
            ON hvo.message_read_receipts(message_id)
        """)
        print("✓ Created index on read receipts")
        
        return True
    
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

if __name__ == "__main__":
    print("\n╔════════════════════════════════════════════════════════════════╗")
    print("║          SETUP MESSAGING SYSTEM                              ║")
    print("╚════════════════════════════════════════════════════════════════╝\n")
    
    if setup_messaging():
        print("\n✓ Messaging system setup complete!")
    else:
        print("\n✗ Messaging system setup failed!")
