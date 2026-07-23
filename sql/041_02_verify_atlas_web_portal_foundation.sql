BEGIN;
DO $$
BEGIN
 IF to_regclass('atlas_app.app_users') IS NULL THEN RAISE EXCEPTION 'atlas_app.app_users is missing'; END IF;
 IF to_regclass('atlas_app.clock_events') IS NULL THEN RAISE EXCEPTION 'atlas_app.clock_events is missing'; END IF;
 RAISE NOTICE 'Module 041 verified successfully.';
END $$;
ROLLBACK;
