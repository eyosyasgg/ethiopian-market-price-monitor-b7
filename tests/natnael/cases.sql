-- Tests case filing, validation, idempotency and filing after resolution.
-- Run after the monitor schema and source observations are loaded.
BEGIN;

DO $$
DECLARE
    v_obs BIGINT;
    v_other BIGINT;
    v_case BIGINT;
    v_repeat_case BIGINT;
    v_new_case BIGINT;
    v_created BOOLEAN;
BEGIN
    SELECT o.observation_id INTO v_obs
    FROM monitor.observation AS o
    WHERE NOT EXISTS (
        SELECT 1
        FROM monitor.review_case AS c
        WHERE c.observation_id = o.observation_id
          AND c.decision IS NULL
    )
    ORDER BY o.observation_id
    LIMIT 1;

    SELECT o.observation_id INTO v_other
    FROM monitor.observation AS o
    WHERE o.observation_id <> v_obs
      AND NOT EXISTS (
          SELECT 1
          FROM monitor.review_case AS c
          WHERE c.observation_id = o.observation_id
            AND c.decision IS NULL
      )
    ORDER BY o.observation_id
    LIMIT 1;

    IF v_obs IS NULL OR v_other IS NULL THEN
        RAISE EXCEPTION 'case tests need at least two observations without open cases';
    END IF;

    -- A valid first filing must create a case.
    SELECT f.case_id, f.created
    INTO v_case, v_created
    FROM monitor.file_case(v_obs, 'Test case reason', 'normal') AS f;

    IF v_case IS NULL OR v_created IS DISTINCT FROM TRUE THEN
        RAISE EXCEPTION 'valid first filing did not create a case';
    END IF;

    -- Invalid priority must be rejected.
    BEGIN
        PERFORM * FROM monitor.file_case(v_other, 'Invalid priority', 'urgent');
        RAISE EXCEPTION 'invalid priority was accepted';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM = 'invalid priority was accepted' THEN RAISE; END IF;
    END;

    -- Empty reason must be rejected.
    BEGIN
        PERFORM * FROM monitor.file_case(v_other, '   ', 'normal');
        RAISE EXCEPTION 'empty reason was accepted';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM = 'empty reason was accepted' THEN RAISE; END IF;
    END;

    -- Unknown observation must be rejected.
    BEGIN
        PERFORM * FROM monitor.file_case(-999999999, 'Unknown observation', 'normal');
        RAISE EXCEPTION 'unknown observation was accepted';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM = 'unknown observation was accepted' THEN RAISE; END IF;
    END;

    -- Repeated filing must return the existing case without creating another.
    SELECT f.case_id, f.created
    INTO v_repeat_case, v_created
    FROM monitor.file_case(v_obs, 'Repeat request', 'high') AS f;

    IF v_repeat_case <> v_case OR v_created IS DISTINCT FROM FALSE THEN
        RAISE EXCEPTION 'repeated filing did not return the existing case correctly';
    END IF;

    -- Resolve the original case.
    UPDATE monitor.review_case
       SET decision = 'Keep',
           resolution_reason = 'Close test case'
     WHERE case_id = v_case;

    -- Filing again after resolution must create a new case.
    SELECT f.case_id, f.created
    INTO v_new_case, v_created
    FROM monitor.file_case(v_obs, 'New case after resolution', 'high') AS f;

    IF v_new_case = v_case OR v_created IS DISTINCT FROM TRUE THEN
        RAISE EXCEPTION 'a new case was not created after resolution';
    END IF;
END;
$$;

ROLLBACK;
