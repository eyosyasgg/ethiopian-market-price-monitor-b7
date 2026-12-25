, timeline AS (
    SELECT months.month, p.price, p.flags, p.observation_ids,
           lag(months.month) OVER chronology AS previous_month,
           lag(p.price) OVER chronology AS previous_price,
           lag(p.flags) OVER chronology AS previous_flags,
           lag(p.observation_ids) OVER chronology AS previous_ids
    FROM months LEFT JOIN monthly p ON p.month = months.month AND p.market_id = %(market)s
    WINDOW chronology AS (ORDER BY months.month)
)
SELECT previous_month, month, previous_price, price, price - previous_price AS change,
       %(threshold)s::numeric AS absolute_threshold, previous_flags, flags, previous_ids, observation_ids
FROM timeline
WHERE abs(price - previous_price) >= %(threshold)s
ORDER BY month
