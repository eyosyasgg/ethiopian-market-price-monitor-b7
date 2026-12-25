CREATE INDEX IF NOT EXISTS report_series_lookup ON monitor.observation
    (commodity_id, unit, price_type, currency, price_flag, observed_on, market_id);
