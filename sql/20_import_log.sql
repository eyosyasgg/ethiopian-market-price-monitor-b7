CREATE TABLE import_run (
    run_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    imported_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    market_sha256 text NOT NULL CHECK (market_sha256 ~ '^[0-9a-f]{64}$'),
    price_sha256 text NOT NULL CHECK (price_sha256 ~ '^[0-9a-f]{64}$'),
    markets_loaded integer NOT NULL CHECK (markets_loaded >= 0),
    observations_loaded integer NOT NULL CHECK (observations_loaded >= 0),
    unchanged integer NOT NULL CHECK (unchanged >= 0),
    rejected integer NOT NULL CHECK (rejected >= 0)
);

CREATE TABLE import_rejection (
    run_id bigint NOT NULL REFERENCES import_run,
    filename text NOT NULL,
    line_number integer NOT NULL CHECK (line_number > 1),
    reason text NOT NULL CHECK (btrim(reason) <> ''),
    PRIMARY KEY (run_id, filename, line_number)
);
