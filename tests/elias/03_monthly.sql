-- Fixture in year 2030: Jan has 10 and 20 (actual) and 40 (aggregate); Feb has 30.
-- By hand: Jan actual n=2 mean=15 min=10 max=20; Jan aggregate n=1 mean=40; Feb actual n=1 mean=30.
SET search_path = monitor;
\set q 'SELECT month, price_flag, observations n, round(mean_price,2) mean, minimum_price min, maximum_price max FROM monthly_summary WHERE market_id=3672 AND month>=DATE ''2030-01-01'' ORDER BY 1,2'
INSERT INTO observation (market_id,commodity_id,observed_on,unit,price_type,currency,price_flag,price) VALUES
 (3672,58,'2030-01-01','KG','Retail','ETB','actual',10), (3672,58,'2030-01-31','KG','Retail','ETB','actual',20),
 (3672,58,'2030-01-15','KG','Retail','ETB','aggregate',40), (3672,58,'2030-02-15','KG','Retail','ETB','actual',30);
\echo 'before refresh: expect 0 rows'
:q;
SELECT refresh_summary();
\echo 'after refresh: expect 3 rows matching the hand values'
:q;
DELETE FROM observation WHERE observed_on >= '2030-01-01';
SELECT refresh_summary();
\echo 'fixture removed: expect 0 rows'
:q;
