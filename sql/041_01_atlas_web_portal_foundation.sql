BEGIN;
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE SCHEMA IF NOT EXISTS atlas_app;
CREATE TABLE IF NOT EXISTS atlas_app.app_users (
 app_user_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 username text NOT NULL UNIQUE,
 display_name text NOT NULL,
 password_hash text NOT NULL,
 active boolean NOT NULL DEFAULT true,
 last_login_at timestamptz,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE IF NOT EXISTS atlas_app.clock_events (
 clock_event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 app_user_id uuid NOT NULL REFERENCES atlas_app.app_users(app_user_id) ON DELETE CASCADE,
 event_type text NOT NULL CHECK(event_type IN ('clock_in','clock_out')),
 event_time timestamptz NOT NULL DEFAULT clock_timestamp(),
 source text NOT NULL DEFAULT 'web',
 notes text
);
CREATE INDEX IF NOT EXISTS ix_clock_events_user_time ON atlas_app.clock_events(app_user_id,event_time DESC);
COMMIT;
