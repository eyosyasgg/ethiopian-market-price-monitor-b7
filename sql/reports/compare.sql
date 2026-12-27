, matched AS (
    SELECT a.month, a.price AS first_price, b.price AS second_price,
           a.price - b.price AS difference,
           a.flags AS first_flags, b.flags AS second_flags,
           a.observation_ids AS first_ids, b.observation_ids AS second_ids
    FROM monthly a JOIN monthly b USING (month)
    WHERE a.market_id = %(market)s AND b.market_id = %(other_market)s
), excluded AS (
    SELECT month FROM months
    EXCEPT
    SELECT month FROM matched
)
SELECT (SELECT count(*) FROM matched) AS matched_months,
       ARRAY(SELECT month FROM excluded ORDER BY month) AS excluded_months,
       COALESCE((SELECT jsonb_agg(to_jsonb(m) ORDER BY month) FROM matched m), '[]'::jsonb) AS comparisons
