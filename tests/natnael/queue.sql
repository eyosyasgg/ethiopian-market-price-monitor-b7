-- Tests filing idempotency and complete review queue ordering.
-- All test writes are rolled back.
BEGIN;

DO $$
DECLARE
    v_obs1 BIGINT;
    v_obs2 BIGINT;
    v_obs3 BIGINT;
    v_high_old BIGINT;
    v_high_new BIGINT;
    v_normal BIGINT;
    v_repeat BIGINT;
    v_created BOOLEAN;
    v_queue_order BIGINT[];
BEGIN
    SELECT o.observation_id INTO v_obs1
    FROM monitor.observation AS o
    WHERE NOT EXISTS (
        SELECT 1 FROM monitor.review_case AS c
        WHERE c.observation_id = o.observation_id
          AND c.decision IS NULL
    )
    ORDER BY o.observation_id
    LIMIT 1;

    SELECT o.observation_id INTO v_obs2
    FROM monitor.observation AS o
    WHERE o.observation_id > v_obs1
      AND NOT EXISTS (
          SELECT 1 FROM monitor.review_case AS c
          WHERE c.observation_id = o.observation_id
            AND c.decision IS NULL
      )
    ORDER BY o.observation_id
    LIMIT 1;

    SELECT o.observation_id INTO v_obs3
    FROM monitor.observation AS o
    WHERE o.observation_id > v_obs2
      AND NOT EXISTS (
          SELECT 1 FROM monitor.review_case AS c
          WHERE c.observation_id = o.observation_id
            AND c.decision IS NULL
      )
    ORDER BY o.observation_id
    LIMIT 1;

    IF v_obs1 IS NULL OR v_obs2 IS NULL OR v_obs3 IS NULL THEN
        RAISE EXCEPTION 'queue test needs three observations without open cases';
    END IF;

    -- First high-priority case.
    SELECT case_id, created INTO v_high_old, v_created
    FROM monitor.file_case(v_obs1, 'Older high priority', 'high');

    IF v_created IS DISTINCT FROM TRUE THEN
        RAISE EXCEPTION 'first high-priority case was not created';
    END IF;

    PERFORM pg_sleep(0.01);

    -- Second high-priority case.
    SELECT case_id, created INTO v_high_new, v_created
    FROM monitor.file_case(v_obs2, 'Newer high priority', 'high');

    IF v_created IS DISTINCT FROM TRUE THEN
        RAISE EXCEPTION 'second high-priority case was not created';
    END IF;

    -- Normal-priority case.
    SELECT case_id, created INTO v_normal, v_created
    FROM monitor.file_case(v_obs3, 'Normal priority', 'normal');

    IF v_created IS DISTINCT FROM TRUE THEN
        RAISE EXCEPTION 'normal-priority case was not created';
    END IF;

    -- Repeated filing must return the original case.
    SELECT case_id, created INTO v_repeat, v_created
    FROM monitor.file_case(v_obs1, 'Repeat filing', 'normal');

    IF v_repeat <> v_high_old OR v_created IS DISTINCT FROM FALSE THEN
        RAISE EXCEPTION 'repeat filing created a duplicate or returned incorrect status';
    END IF;

    -- Check the complete order of these three cases.
    SELECT array_agg(q.case_id ORDER BY
        CASE q.priority WHEN 'high' THEN 0 ELSE 1 END,
        q.opened_at,
        q.case_id
    )
    INTO v_queue_order
    FROM monitor.review_queue AS q
    WHERE q.case_id IN (v_high_old, v_high_new, v_normal);

    IF v_queue_order IS DISTINCT FROM
       ARRAY[v_high_old, v_high_new, v_normal]::BIGINT[] THEN
        RAISE EXCEPTION 'incorrect queue order: %', v_queue_order;
    END IF;
END;
$$;

ROLLBACK;
