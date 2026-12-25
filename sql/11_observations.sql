CREATE TABLE observation (
    observation_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    market_id integer NOT NULL REFERENCES market,
    commodity_id integer NOT NULL REFERENCES commodity,
    observed_on date NOT NULL CHECK (isfinite(observed_on)),
    unit text NOT NULL CHECK (btrim(unit) <> ''),
    price_type text NOT NULL CHECK (price_type IN ('Retail', 'Wholesale')),
    currency text NOT NULL CHECK (currency ~ '^[A-Z]{3}$'),
    price_flag text NOT NULL CHECK (btrim(price_flag) <> ''),
    price numeric NOT NULL CHECK (price >= 0 AND price < 'Infinity'::numeric),
    usd_price numeric CHECK (usd_price >= 0 AND usd_price < 'Infinity'::numeric),
    UNIQUE (market_id, observed_on, commodity_id, unit, price_type, currency)
);
