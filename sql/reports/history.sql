SELECT months.month, p.price, p.flags, p.observation_ids
FROM months LEFT JOIN monthly p ON p.month = months.month AND p.market_id = %(market)s
ORDER BY months.month
