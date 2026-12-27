\set VERBOSITY terse
SET search_path = monitor;
BEGIN;
\echo '1a duplicate market_id: expect unique violation'
SAVEPOINT s; INSERT INTO market VALUES (458,'Copy','ETH',NULL,NULL,NULL,NULL); ROLLBACK TO s;
\echo '1b no coordinates: expect success'
INSERT INTO market VALUES (900001,'No coords','ETH',NULL,NULL,NULL,NULL);
\echo '1c latitude 95: expect check violation'
SAVEPOINT s; INSERT INTO market VALUES (900002,'Bad lat','ETH',NULL,NULL,95,39); ROLLBACK TO s;
\echo '1d only latitude given: see what happens'
INSERT INTO market VALUES (900003,'Half coords','ETH',NULL,NULL,9,NULL);
\echo '1e duplicate commodity_id: expect unique violation'
SAVEPOINT s; INSERT INTO commodity VALUES (58,'Copy','x'); ROLLBACK TO s;
ROLLBACK;
