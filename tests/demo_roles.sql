-- Test logins for a disposable PostgreSQL cluster. Safe to run more than once.
-- They have no passwords. For a shared server, create individual logins with
-- passwords and grant the same group roles instead.
DO $$
DECLARE
    login record;
BEGIN
    FOR login IN
        SELECT * FROM (VALUES
            ('demo_analyst', 'price_analyst'),
            ('demo_reviewer', 'price_reviewer'),
            ('demo_other_reviewer', 'price_reviewer'),
            ('demo_importer', 'price_importer')
        ) AS logins (name, group_role)
    LOOP
        IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = login.name) THEN
            EXECUTE format('CREATE ROLE %I LOGIN IN ROLE %I', login.name, login.group_role);
        END IF;
    END LOOP;
END
$$;
