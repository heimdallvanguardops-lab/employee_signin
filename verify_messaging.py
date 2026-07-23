#!/usr/bin/env python3
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path.cwd() / '.env')
from db import fetch_all

# Verify messaging tables exist
tables = fetch_all('''
    SELECT table_name FROM information_schema.tables 
    WHERE table_schema = 'hvo' 
    AND table_name IN ('messages', 'messages_conversations', 'conversation_participants', 'message_read_receipts')
    ORDER BY table_name
''')
print('Messaging tables created:')
for t in tables:
    print(f'  - {t["table_name"]}')
