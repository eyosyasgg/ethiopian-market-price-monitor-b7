CREATE TABLE market (
    market_id integer PRIMARY KEY CHECK (market_id > 0),
    name text NOT NULL CHECK (btrim(name) <> ''),
    country_code text NOT NULL CHECK (country_code = 'ETH'),
    admin1 text,
    admin2 text,
    latitude numeric CHECK (latitude BETWEEN -90 AND 90),
    longitude numeric CHECK (longitude BETWEEN -180 AND 180)
);

CREATE TABLE commodity (
    commodity_id integer PRIMARY KEY CHECK (commodity_id > 0),
    name text NOT NULL CHECK (btrim(name) <> ''),
    category text NOT NULL CHECK (btrim(category) <> '')
);
