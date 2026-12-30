CREATE VIEW monthly_prices AS
SELECT market_id, commodity_id, unit, price_type, currency,
       date_trunc('month', observed_on::timestamp)::date AS month,
       price_flag, price, observation_id, observed_on
FROM observation;

CREATE MATERIALIZED VIEW monthly_summary AS
SELECT market_id, commodity_id, unit, price_type, currency, month, price_flag,
       count(*) AS observations, avg(price) AS mean_price,
       min(price) AS minimum_price, max(price) AS maximum_price
FROM monthly_prices
GROUP BY market_id, commodity_id, unit, price_type, currency, month, price_flag;

CREATE FUNCTION refresh_summary() RETURNS void
LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
    REFRESH MATERIALIZED VIEW monitor.monthly_summary
$$;
