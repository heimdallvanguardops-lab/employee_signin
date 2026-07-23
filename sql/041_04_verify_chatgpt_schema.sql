-- Verification script for ChatGPT Conversations Schema
-- Run this after applying 041_03_chatgpt_conversations_schema.sql

SELECT 'Checking ChatGPT Schema...' as status;

-- Check if schema exists
SELECT schema_name FROM information_schema.schemata WHERE schema_name = 'chatgpt' AS schema_exists;

-- Check all tables
SELECT table_name FROM information_schema.tables WHERE table_schema = 'chatgpt' ORDER BY table_name;

-- Check conversations table structure
\d chatgpt.conversations

-- Check messages table structure
\d chatgpt.messages

-- Check projects table structure
\d chatgpt.projects

-- Check project_conversations table structure
\d chatgpt.project_conversations

-- Check files table structure
\d chatgpt.files

-- Verify indexes
SELECT indexname FROM pg_indexes WHERE schemaname = 'chatgpt' ORDER BY indexname;

SELECT 'Schema verification complete!' as status;
