\set VERBOSITY terse
SET search_path = monitor;
BEGIN;
\set ins 'INSERT INTO observation (market_id,commodity_id,observed_on,unit,price_type,currency,price_flag,price)'
\echo '2a unknown market: expect FK violation'
SAVEPOINT s; :ins VALUES (999999,58,'2030-01-15','KG','Retail','ETB','actual',10); ROLLBACK TO s;
\echo '2b first row: success'
:ins VALUES (3672,58,'2030-01-15','KG','Retail','ETB','actual',10);
\echo '2c same key again: expect unique violation'
SAVEPOINT s; :ins VALUES (3672,58,'2030-01-15','KG','Retail','ETB','actual',11); ROLLBACK TO s;
\echo '2d same key, other flag: expect unique violation (flag is not in the key)'
SAVEPOINT s; :ins VALUES (3672,58,'2030-01-15','KG','Retail','ETB','aggregate',11); ROLLBACK TO s;
\echo '2e same date, two other series: expect success'
:ins VALUES (3672,58,'2030-01-15','100 KG','Retail','ETB','actual',900);
:ins VALUES (3672,58,'2030-01-15','KG','Wholesale','ETB','actual',9);
\echo '2f delete a referenced market: expect FK violation'
SAVEPOINT s; DELETE FROM market WHERE market_id = 3672; ROLLBACK TO s;
ROLLBACK;
