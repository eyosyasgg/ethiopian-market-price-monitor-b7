-- Use in an isolated learning cluster. For shared servers, create individual
-- authenticated logins and grant the same group roles instead.
CREATE ROLE demo_analyst LOGIN IN ROLE price_analyst;
CREATE ROLE demo_reviewer LOGIN IN ROLE price_reviewer;
CREATE ROLE demo_other_reviewer LOGIN IN ROLE price_reviewer;
CREATE ROLE demo_importer LOGIN IN ROLE price_importer;
