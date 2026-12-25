, totals AS (
    SELECT market_id, count(DISTINCT month) AS months_with_price
    FROM selected GROUP BY market_id
), flag_counts AS (
    SELECT market_id, price_flag, count(DISTINCT month) AS flag_months
    FROM selected GROUP BY market_id, price_flag
)
SELECT m.market_id, m.name AS market, coalesce(t.months_with_price, 0) AS months_with_price,
       (SELECT jsonb_object_agg(requested.flag, coalesce(f.flag_months, 0))
        FROM unnest(%(flags)s::text[]) AS requested(flag)
        LEFT JOIN flag_counts f ON f.market_id = m.market_id AND f.price_flag = requested.flag) AS by_flag
FROM monitor.market m LEFT JOIN totals t USING (market_id)
WHERE (%(area)s::text IS NULL OR m.admin1 = %(area)s)
ORDER BY m.market_id
