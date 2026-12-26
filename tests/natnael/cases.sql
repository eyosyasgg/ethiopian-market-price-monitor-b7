-- Run with psql after the monitor schema and source observations are loaded.
BEGIN;
DO $$
DECLARE
    v_obs BIGINT;
    v_other BIGINT;
    v_case BIGINT;
    v_new_case BIGINT;
BEGIN
    SELECT observation_id INTO v_obs
    FROM monitor.observation ORDER BY observation_id LIMIT 1;
    SELECT observation_id INTO v_other
    FROM monitor.observation
    WHERE observation_id <> v_obs ORDER BY observation_id LIMIT 1;

    IF v_obs IS NULL OR v_other IS NULL THEN
        RAISE EXCEPTION 'case tests need at least two source observations';
    END IF;

    SELECT f.case_id INTO v_case
    FROM monitor.file_case(v_obs, 'Test case reason', 'normal') AS f;
    IF v_case IS NULL THEN RAISE EXCEPTION 'valid case was not created'; END IF;

    BEGIN
        PERFORM * FROM monitor.file_case(v_other, 'Invalid priority', 'urgent');
        RAISE EXCEPTION 'invalid priority was accepted';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM = 'invalid priority was accepted' THEN RAISE; END IF;
    END;

    BEGIN
        PERFORM * FROM monitor.file_case(v_other, '   ', 'normal');
        RAISE EXCEPTION 'empty reason was accepted';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM = 'empty reason was accepted' THEN RAISE; END IF;
    END;

    BEGIN
        PERFORM * FROM monitor.file_case(-999999999, 'Unknown observation', 'normal');
        RAISE EXCEPTION 'unknown observation was accepted';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM = 'unknown observation was accepted' THEN RAISE; END IF;
    END;

    -- Repeated filing returns the existing open case, not a duplicate.
    IF (SELECT f.case_id FROM monitor.file_case(v_obs, 'Repeat request', 'high') AS f)
       <> v_case THEN
        RAISE EXCEPTION 'repeat filing did not return the existing case';
    END IF;

    UPDATE monitor.review_case
       SET decision = 'Keep', resolution_reason = 'Close test case'
     WHERE case_id = v_case;

    SELECT f.case_id INTO v_new_case
    FROM monitor.file_case(v_obs, 'New case after resolution', 'high') AS f;
    IF v_new_case = v_case THEN
        RAISE EXCEPTION 'a new case was not created after resolution';
    END IF;
END;
$$;
ROLLBACK;
