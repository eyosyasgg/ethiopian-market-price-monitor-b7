WITH RECURSIVE months(month) AS (
    SELECT %(start)s::date
    UNION ALL
    SELECT (month + interval '1 month')::date
    FROM months WHERE month < %(end)s::date
), selected AS (
    SELECT *
    FROM monitor.monthly_prices
    WHERE observed_on >= %(start)s::date
      AND observed_on < %(end)s::date + interval '1 month'
      AND commodity_id = %(commodity)s AND unit = %(unit)s
      AND price_type = %(price_type)s AND currency = %(currency)s
      AND price_flag = ANY(%(flags)s)
), monthly AS (
    SELECT market_id, month, avg(price) AS price, array_agg(DISTINCT price_flag) AS flags,
           array_agg(observation_id ORDER BY observation_id) AS observation_ids
    FROM selected GROUP BY market_id, month
)
