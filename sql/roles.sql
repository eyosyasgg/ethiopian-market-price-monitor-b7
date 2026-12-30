-- Run once per PostgreSQL cluster as a role administrator.
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'price_analyst') THEN
        CREATE ROLE price_analyst NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'price_reviewer') THEN
        CREATE ROLE price_reviewer NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'price_importer') THEN
        CREATE ROLE price_importer NOLOGIN;
    END IF;
END
$$;
GRANT price_analyst TO price_reviewer;
