-- Coverage report (origin/main sql/reports) with the B7 inputs for Afar, 2025.
-- Run on a freshly loaded database, before the index exists.
ANALYZE monitor.observation; ANALYZE monitor.market;
\o
CREATE TEMP TABLE before_rows AS
WITH RECURSIVE months(month) AS (
    SELECT '2025-01-01'::date
    UNION ALL
    SELECT (month + interval '1 month')::date
    FROM months WHERE month < '2025-12-01'::date
), selected AS (
    SELECT *
    FROM monitor.monthly_prices
    WHERE observed_on >= '2025-01-01'::date
      AND observed_on < '2025-12-01'::date + interval '1 month'
      AND commodity_id = 58 AND unit = '100 KG'
      AND price_type = 'Retail' AND currency = 'ETB'
      AND price_flag = ANY('{actual}')
), monthly AS (
    SELECT market_id, month, avg(price) AS price, array_agg(DISTINCT price_flag) AS flags,
           array_agg(observation_id ORDER BY observation_id) AS observation_ids
    FROM selected GROUP BY market_id, month
)
, totals AS (
    SELECT market_id, count(DISTINCT month) AS months_with_price
    FROM selected GROUP BY market_id
), flag_counts AS (
    SELECT market_id, price_flag, count(DISTINCT month) AS flag_months
    FROM selected GROUP BY market_id, price_flag
)
SELECT m.market_id, m.name AS market, coalesce(t.months_with_price, 0) AS months_with_price,
       (SELECT jsonb_object_agg(requested.flag, coalesce(f.flag_months, 0))
        FROM unnest('{actual}'::text[]) AS requested(flag)
        LEFT JOIN flag_counts f ON f.market_id = m.market_id AND f.price_flag = requested.flag) AS by_flag
FROM monitor.market m LEFT JOIN totals t USING (market_id)
WHERE ('Afar'::text IS NULL OR m.admin1 = 'Afar')
ORDER BY m.market_id;
\o tests/elias/plan-before.txt
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
WITH RECURSIVE months(month) AS (
    SELECT '2025-01-01'::date
    UNION ALL
    SELECT (month + interval '1 month')::date
    FROM months WHERE month < '2025-12-01'::date
), selected AS (
    SELECT *
    FROM monitor.monthly_prices
    WHERE observed_on >= '2025-01-01'::date
      AND observed_on < '2025-12-01'::date + interval '1 month'
      AND commodity_id = 58 AND unit = '100 KG'
      AND price_type = 'Retail' AND currency = 'ETB'
      AND price_flag = ANY('{actual}')
), monthly AS (
    SELECT market_id, month, avg(price) AS price, array_agg(DISTINCT price_flag) AS flags,
           array_agg(observation_id ORDER BY observation_id) AS observation_ids
    FROM selected GROUP BY market_id, month
)
, totals AS (
    SELECT market_id, count(DISTINCT month) AS months_with_price
    FROM selected GROUP BY market_id
), flag_counts AS (
    SELECT market_id, price_flag, count(DISTINCT month) AS flag_months
    FROM selected GROUP BY market_id, price_flag
)
SELECT m.market_id, m.name AS market, coalesce(t.months_with_price, 0) AS months_with_price,
       (SELECT jsonb_object_agg(requested.flag, coalesce(f.flag_months, 0))
        FROM unnest('{actual}'::text[]) AS requested(flag)
        LEFT JOIN flag_counts f ON f.market_id = m.market_id AND f.price_flag = requested.flag) AS by_flag
FROM monitor.market m LEFT JOIN totals t USING (market_id)
WHERE ('Afar'::text IS NULL OR m.admin1 = 'Afar')
ORDER BY m.market_id;
\o
\i sql/report_index.sql
ANALYZE monitor.observation;
CREATE TEMP TABLE after_rows AS
WITH RECURSIVE months(month) AS (
    SELECT '2025-01-01'::date
    UNION ALL
    SELECT (month + interval '1 month')::date
    FROM months WHERE month < '2025-12-01'::date
), selected AS (
    SELECT *
    FROM monitor.monthly_prices
    WHERE observed_on >= '2025-01-01'::date
      AND observed_on < '2025-12-01'::date + interval '1 month'
      AND commodity_id = 58 AND unit = '100 KG'
      AND price_type = 'Retail' AND currency = 'ETB'
      AND price_flag = ANY('{actual}')
), monthly AS (
    SELECT market_id, month, avg(price) AS price, array_agg(DISTINCT price_flag) AS flags,
           array_agg(observation_id ORDER BY observation_id) AS observation_ids
    FROM selected GROUP BY market_id, month
)
, totals AS (
    SELECT market_id, count(DISTINCT month) AS months_with_price
    FROM selected GROUP BY market_id
), flag_counts AS (
    SELECT market_id, price_flag, count(DISTINCT month) AS flag_months
    FROM selected GROUP BY market_id, price_flag
)
SELECT m.market_id, m.name AS market, coalesce(t.months_with_price, 0) AS months_with_price,
       (SELECT jsonb_object_agg(requested.flag, coalesce(f.flag_months, 0))
        FROM unnest('{actual}'::text[]) AS requested(flag)
        LEFT JOIN flag_counts f ON f.market_id = m.market_id AND f.price_flag = requested.flag) AS by_flag
FROM monitor.market m LEFT JOIN totals t USING (market_id)
WHERE ('Afar'::text IS NULL OR m.admin1 = 'Afar')
ORDER BY m.market_id;
\o tests/elias/plan-after.txt
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
WITH RECURSIVE months(month) AS (
    SELECT '2025-01-01'::date
    UNION ALL
    SELECT (month + interval '1 month')::date
    FROM months WHERE month < '2025-12-01'::date
), selected AS (
    SELECT *
    FROM monitor.monthly_prices
    WHERE observed_on >= '2025-01-01'::date
      AND observed_on < '2025-12-01'::date + interval '1 month'
      AND commodity_id = 58 AND unit = '100 KG'
      AND price_type = 'Retail' AND currency = 'ETB'
      AND price_flag = ANY('{actual}')
), monthly AS (
    SELECT market_id, month, avg(price) AS price, array_agg(DISTINCT price_flag) AS flags,
           array_agg(observation_id ORDER BY observation_id) AS observation_ids
    FROM selected GROUP BY market_id, month
)
, totals AS (
    SELECT market_id, count(DISTINCT month) AS months_with_price
    FROM selected GROUP BY market_id
), flag_counts AS (
    SELECT market_id, price_flag, count(DISTINCT month) AS flag_months
    FROM selected GROUP BY market_id, price_flag
)
SELECT m.market_id, m.name AS market, coalesce(t.months_with_price, 0) AS months_with_price,
       (SELECT jsonb_object_agg(requested.flag, coalesce(f.flag_months, 0))
        FROM unnest('{actual}'::text[]) AS requested(flag)
        LEFT JOIN flag_counts f ON f.market_id = m.market_id AND f.price_flag = requested.flag) AS by_flag
FROM monitor.market m LEFT JOIN totals t USING (market_id)
WHERE ('Afar'::text IS NULL OR m.admin1 = 'Afar')
ORDER BY m.market_id;
\o
SELECT (SELECT count(*) FROM before_rows) rows_before, (SELECT count(*) FROM after_rows) rows_after,
 (SELECT count(*) FROM ((TABLE before_rows EXCEPT ALL TABLE after_rows) UNION ALL (TABLE after_rows EXCEPT ALL TABLE before_rows)) d) differing;
