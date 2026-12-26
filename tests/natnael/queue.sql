-- Checks filing idempotency and queue ordering. All test writes are rolled back.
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
BEGIN
    SELECT observation_id INTO v_obs1 FROM monitor.observation ORDER BY observation_id LIMIT 1;
    SELECT observation_id INTO v_obs2 FROM monitor.observation WHERE observation_id > v_obs1 ORDER BY observation_id LIMIT 1;
    SELECT observation_id INTO v_obs3 FROM monitor.observation WHERE observation_id > v_obs2 ORDER BY observation_id LIMIT 1;
    IF v_obs3 IS NULL THEN RAISE EXCEPTION 'queue test needs three observations'; END IF;

    SELECT case_id INTO v_high_old FROM monitor.file_case(v_obs1, 'Older high priority', 'high');
    PERFORM pg_sleep(0.01);
    SELECT case_id INTO v_high_new FROM monitor.file_case(v_obs2, 'Newer high priority', 'high');
    SELECT case_id INTO v_normal FROM monitor.file_case(v_obs3, 'Normal priority', 'normal');
    SELECT case_id INTO v_repeat FROM monitor.file_case(v_obs1, 'Repeat filing', 'normal');

    IF v_repeat <> v_high_old THEN RAISE EXCEPTION 'repeat filing created a duplicate'; END IF;

    IF (SELECT case_id FROM monitor.review_queue
        ORDER BY CASE priority WHEN 'high' THEN 0 ELSE 1 END, opened_at, case_id
        LIMIT 1) <> v_high_old THEN
        RAISE EXCEPTION 'oldest high-priority case is not first';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM monitor.review_queue
        WHERE case_id = v_high_new AND priority = 'high'
    ) OR NOT EXISTS (
        SELECT 1 FROM monitor.review_queue
        WHERE case_id = v_normal AND priority = 'normal'
    ) THEN
        RAISE EXCEPTION 'queue is missing a filed case';
    END IF;
END;
$$;
ROLLBACK;
