BEGIN;

-- Create schema for ChatGPT integration
CREATE SCHEMA IF NOT EXISTS chatgpt;

-- Create conversations table
CREATE TABLE IF NOT EXISTS chatgpt.conversations (
    conversation_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES atlas_app.app_users(app_user_id) ON DELETE CASCADE,
    title text NOT NULL,
    chatgpt_conversation_id text,
    description text,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    imported_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    metadata jsonb
);

-- Create messages table
CREATE TABLE IF NOT EXISTS chatgpt.messages (
    message_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id uuid NOT NULL REFERENCES chatgpt.conversations(conversation_id) ON DELETE CASCADE,
    role text NOT NULL CHECK(role IN ('user', 'assistant', 'system')),
    content text NOT NULL,
    message_index integer,
    created_at timestamptz,
    updated_at timestamptz,
    metadata jsonb
);

-- Create projects table
CREATE TABLE IF NOT EXISTS chatgpt.projects (
    project_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES atlas_app.app_users(app_user_id) ON DELETE CASCADE,
    name text NOT NULL,
    description text,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    metadata jsonb
);

-- Create project_conversations junction table
CREATE TABLE IF NOT EXISTS chatgpt.project_conversations (
    project_conversation_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id uuid NOT NULL REFERENCES chatgpt.projects(project_id) ON DELETE CASCADE,
    conversation_id uuid NOT NULL REFERENCES chatgpt.conversations(conversation_id) ON DELETE CASCADE,
    added_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    UNIQUE(project_id, conversation_id)
);

-- Create files table
CREATE TABLE IF NOT EXISTS chatgpt.files (
    file_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id uuid NOT NULL REFERENCES chatgpt.conversations(conversation_id) ON DELETE CASCADE,
    project_id uuid REFERENCES chatgpt.projects(project_id) ON DELETE SET NULL,
    filename text NOT NULL,
    file_type text,
    file_size integer,
    uploaded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    metadata jsonb
);

-- Create indexes
CREATE INDEX IF NOT EXISTS ix_conversations_user_id ON chatgpt.conversations(user_id);
CREATE INDEX IF NOT EXISTS ix_messages_conversation_id ON chatgpt.messages(conversation_id);
CREATE INDEX IF NOT EXISTS ix_messages_created_at ON chatgpt.messages(created_at DESC);
CREATE INDEX IF NOT EXISTS ix_projects_user_id ON chatgpt.projects(user_id);
CREATE INDEX IF NOT EXISTS ix_files_conversation_id ON chatgpt.files(conversation_id);
CREATE INDEX IF NOT EXISTS ix_files_project_id ON chatgpt.files(project_id);

COMMIT;
