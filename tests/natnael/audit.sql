-- Checks all decisions, reviewer/time/reason audit, direct SQL audit,
-- already-resolved protection and source-price immutability.
BEGIN;
DO $$
DECLARE
    v_obs BIGINT;
    v_case BIGINT;
    v_decision TEXT;
    v_before NUMERIC;
    v_after NUMERIC;
    v_count INTEGER;
BEGIN
    FOR v_obs, v_decision IN
        SELECT observation_id, decision
        FROM (
            SELECT observation_id, row_number() OVER (ORDER BY observation_id) AS rn
            FROM monitor.observation
        ) s
        CROSS JOIN (VALUES
            (1, 'Keep'), (2, 'Follow up'), (3, 'Insufficient evidence')
        ) d(rn, decision)
        WHERE s.rn = d.rn
    LOOP
        SELECT price INTO v_before FROM monitor.observation WHERE observation_id = v_obs;
        SELECT case_id INTO v_case
        FROM monitor.file_case(v_obs, 'Audit test case', 'normal');
        UPDATE monitor.review_case
           SET decision = v_decision,
               resolution_reason = 'Direct SQL audit test'
         WHERE case_id = v_case;

        SELECT count(*) INTO v_count
        FROM monitor.resolution_audit
        WHERE case_id = v_case
          AND reviewer = session_user
          AND resolved_at IS NOT NULL
          AND decision = v_decision
          AND reason = 'Direct SQL audit test';
        IF v_count <> 1 THEN RAISE EXCEPTION 'audit row missing or incorrect'; END IF;

        BEGIN
            PERFORM monitor.resolve_case(v_case, 'Keep', 'Second resolution');
            RAISE EXCEPTION 'already-resolved case was accepted';
        EXCEPTION WHEN raise_exception THEN
            IF SQLERRM = 'already-resolved case was accepted' THEN RAISE; END IF;
        END;

        SELECT price INTO v_after FROM monitor.observation WHERE observation_id = v_obs;
        IF v_before IS DISTINCT FROM v_after THEN
            RAISE EXCEPTION 'source observation price changed';
        END IF;
    END LOOP;
END;
$$;
ROLLBACK;
