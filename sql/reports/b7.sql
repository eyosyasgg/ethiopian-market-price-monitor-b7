-- Section B, Group 7 extension to Market comparison.
, paired AS (
    SELECT months.month, a.price AS first_price, b.price AS second_price,
           a.observation_ids AS first_ids, b.observation_ids AS second_ids
    FROM months
    LEFT JOIN monthly a ON a.month = months.month AND a.market_id = %(market)s
    LEFT JOIN monthly b ON b.month = months.month AND b.market_id = %(other_market)s
), evaluated AS (
    SELECT month, first_price, second_price,
           max(first_price) OVER prior AS first_high,
           max(second_price) OVER prior AS second_high,
           count(*) FILTER (WHERE first_price IS NOT NULL AND second_price IS NOT NULL)
               OVER prior AS prior_pairs
    FROM paired
    WINDOW prior AS (ORDER BY month ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING)
)
SELECT e.month, CASE WHEN first_price > first_high THEN %(market)s ELSE %(other_market)s END AS breakout_market_id,
       first_price, first_high, second_price, second_high,
       (SELECT jsonb_agg(jsonb_build_object(
           'month', p.month, 'first_ids', p.first_ids, 'second_ids', p.second_ids,
           'first_price', p.first_price, 'second_price', p.second_price) ORDER BY p.month)
        FROM paired p
        WHERE p.month BETWEEN e.month - interval '3 months' AND e.month) AS evidence
FROM evaluated e
WHERE prior_pairs = 3 AND first_price IS NOT NULL AND second_price IS NOT NULL
  AND (first_price > first_high) <> (second_price > second_high)
ORDER BY e.month
