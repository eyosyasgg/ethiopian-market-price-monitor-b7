-- Test-only loader (the real importer is Eman's part). Run from the repository root.
CREATE SCHEMA monitor;
SET search_path = monitor;
\i sql/10_catalog.sql
\i sql/11_observations.sql
\i sql/12_monthly.sql
CREATE TEMP TABLE m (id int, name text, iso text, a1 text, a2 text, lat numeric, lon numeric);
\copy m FROM 'wfp_markets_eth.csv' CSV HEADER
INSERT INTO market SELECT * FROM m;
CREATE TEMP TABLE p (d date, a1 text, a2 text, market text, market_id int, lat text, lon text,
  category text, commodity text, commodity_id int, unit text, flag text, ptype text,
  currency text, price numeric, usd numeric);
\copy p FROM 'wfp_food_prices_eth.csv' CSV HEADER
INSERT INTO commodity SELECT DISTINCT commodity_id, commodity, category FROM p;
INSERT INTO observation (market_id, commodity_id, observed_on, unit, price_type, currency, price_flag, price, usd_price)
  SELECT market_id, commodity_id, d, unit, ptype, currency, flag, price, usd FROM p;
SELECT (SELECT count(*) FROM market) markets, (SELECT count(*) FROM commodity) commodities,
       (SELECT count(*) FROM observation) observations;
SELECT count(*) FILTER (WHERE latitude IS NULL) no_lat, count(*) FILTER (WHERE longitude IS NULL) no_lon,
       count(*) FILTER (WHERE admin1 IS NULL) no_admin1, count(*) FILTER (WHERE admin2 IS NULL) no_admin2 FROM market;
