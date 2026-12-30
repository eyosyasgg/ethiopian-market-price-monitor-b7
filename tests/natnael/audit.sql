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
    v_resolved BOOLEAN;
    v_tested INTEGER := 0;
BEGIN
    FOR v_obs, v_decision IN
        SELECT observation_id, decision
        FROM (
            SELECT observation_id,
                   row_number() OVER (ORDER BY observation_id) AS rn
            FROM monitor.observation AS o
            WHERE NOT EXISTS (
                SELECT 1
                FROM monitor.review_case AS c
                WHERE c.observation_id = o.observation_id
                  AND c.decision IS NULL
            )
        ) AS s
        CROSS JOIN (VALUES
            (1, 'Keep'),
            (2, 'Follow up'),
            (3, 'Insufficient evidence')
        ) AS d(rn, decision)
        WHERE s.rn = d.rn
    LOOP
        v_tested := v_tested + 1;

        SELECT price INTO v_before
        FROM monitor.observation
        WHERE observation_id = v_obs;

        SELECT case_id INTO v_case
        FROM monitor.file_case(v_obs, 'Audit test case', 'normal');

        IF v_case IS NULL THEN
            RAISE EXCEPTION 'audit test case was not created';
        END IF;

        -- Direct SQL resolution must activate the audit trigger.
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

        IF v_count <> 1 THEN
            RAISE EXCEPTION 'audit row missing or incorrect for decision %', v_decision;
        END IF;

        -- An already-resolved case must return FALSE.
        SELECT monitor.resolve_case(
            v_case, 'Keep', 'Second resolution'
        ) INTO v_resolved;

        IF v_resolved IS DISTINCT FROM FALSE THEN
            RAISE EXCEPTION 'already-resolved case did not return FALSE';
        END IF;

        -- Resolving a case must not change its source observation price.
        SELECT price INTO v_after
        FROM monitor.observation
        WHERE observation_id = v_obs;

        IF v_before IS DISTINCT FROM v_after THEN
            RAISE EXCEPTION 'source observation price changed';
        END IF;
    END LOOP;

    IF v_tested <> 3 THEN
        RAISE EXCEPTION 'audit test requires three available observations; tested %', v_tested;
    END IF;
END;
$$;

ROLLBACK;
