-- Natnael: review cases and resolution audit.
-- Run after Elias's catalog and observation scripts, with monitor as the schema.

CREATE TABLE monitor.review_case (
    case_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    observation_id BIGINT NOT NULL
        REFERENCES monitor.observation (observation_id),
    opened_by NAME NOT NULL DEFAULT session_user,
    opened_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    reason TEXT NOT NULL CHECK (btrim(reason) <> ''),
    priority TEXT NOT NULL CHECK (priority IN ('normal', 'high')),
    decision TEXT CHECK (decision IN ('Keep', 'Follow up', 'Insufficient evidence')),
    resolution_reason TEXT
        CHECK (resolution_reason IS NULL OR btrim(resolution_reason) <> ''),
    CONSTRAINT review_case_resolution_pair
        CHECK ((decision IS NULL) = (resolution_reason IS NULL))
);

-- Only one unresolved case may exist for an observation.
CREATE UNIQUE INDEX one_open_case_per_observation
    ON monitor.review_case (observation_id)
    WHERE decision IS NULL;

CREATE TABLE monitor.resolution_audit (
    case_id BIGINT PRIMARY KEY
        REFERENCES monitor.review_case (case_id),
    reviewer NAME NOT NULL,
    resolved_at TIMESTAMPTZ NOT NULL,
    decision TEXT NOT NULL
        CHECK (decision IN ('Keep', 'Follow up', 'Insufficient evidence')),
    reason TEXT NOT NULL CHECK (btrim(reason) <> '')
);
