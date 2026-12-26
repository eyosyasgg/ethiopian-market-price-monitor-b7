-- Natnael: idempotent case filing and open review queue.

CREATE OR REPLACE FUNCTION monitor.file_case(
    p_observation_id BIGINT,
    p_reason TEXT,
    p_priority TEXT
) RETURNS TABLE (case_id BIGINT, created BOOLEAN)
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    v_case_id BIGINT;
BEGIN
    IF p_reason IS NULL OR btrim(p_reason) = '' THEN
        RAISE EXCEPTION 'a non-empty case reason is required';
    END IF;

    IF p_priority IS NULL OR p_priority NOT IN ('normal', 'high') THEN
        RAISE EXCEPTION 'priority must be normal or high';
    END IF;

    -- Serialize filings for the same observation, including concurrent requests.
    PERFORM 1
    FROM monitor.observation
    WHERE observation_id = p_observation_id
    FOR NO KEY UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'observation % does not exist', p_observation_id;
    END IF;

    SELECT c.case_id
      INTO v_case_id
      FROM monitor.review_case AS c
     WHERE c.observation_id = p_observation_id
       AND c.decision IS NULL;

    created := NOT FOUND;

    IF created THEN
        INSERT INTO monitor.review_case (observation_id, reason, priority)
        VALUES (p_observation_id, p_reason, p_priority)
        RETURNING review_case.case_id INTO v_case_id;
    END IF;

    case_id := v_case_id;
    RETURN NEXT;
END;
$$;

CREATE OR REPLACE VIEW monitor.review_queue AS
SELECT c.case_id, c.observation_id, c.opened_by, c.opened_at,
       c.priority, c.reason,
       o.observed_on, o.market_id, m.name AS market,
       o.commodity_id, p.name AS commodity,
       o.unit, o.price_type, o.currency, o.price_flag, o.price
FROM monitor.review_case AS c
JOIN monitor.observation AS o USING (observation_id)
JOIN monitor.market AS m USING (market_id)
JOIN monitor.commodity AS p USING (commodity_id)
WHERE c.decision IS NULL;
