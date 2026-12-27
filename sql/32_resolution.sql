-- Natnael: single-winner resolution, immutable resolution and audit history.

CREATE OR REPLACE FUNCTION monitor.audit_resolution()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, pg_temp
AS $$
BEGIN
    IF OLD.decision IS NOT NULL
       AND (NEW.decision, NEW.resolution_reason)
           IS DISTINCT FROM (OLD.decision, OLD.resolution_reason) THEN
        RAISE EXCEPTION 'case % is already resolved', OLD.case_id;
    END IF;

    IF OLD.decision IS NULL AND NEW.decision IS NOT NULL THEN
        INSERT INTO monitor.resolution_audit
            (case_id, reviewer, resolved_at, decision, reason)
        VALUES
            (NEW.case_id, session_user, clock_timestamp(),
             NEW.decision, NEW.resolution_reason);
    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS audit_resolution_trigger ON monitor.review_case;
CREATE TRIGGER audit_resolution_trigger
AFTER UPDATE OF decision, resolution_reason ON monitor.review_case
FOR EACH ROW
EXECUTE FUNCTION monitor.audit_resolution();

CREATE OR REPLACE FUNCTION monitor.resolve_case(
    p_case_id BIGINT,
    p_decision TEXT,
    p_reason TEXT
) RETURNS BOOLEAN
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, pg_temp
AS $$
BEGIN
    IF p_decision IS NULL
       OR p_decision NOT IN ('Keep', 'Follow up', 'Insufficient evidence')
       OR p_reason IS NULL
       OR btrim(p_reason) = '' THEN
        RAISE EXCEPTION 'a valid decision and non-empty resolution reason are required';
    END IF;

    UPDATE monitor.review_case
       SET decision = p_decision,
           resolution_reason = p_reason
     WHERE case_id = p_case_id
       AND decision IS NULL;

    RETURN FOUND;
END;
$$;

CREATE OR REPLACE VIEW monitor.case_history AS
SELECT c.case_id, c.observation_id, c.opened_by, c.opened_at,
       c.priority, c.reason,
       CASE WHEN c.decision IS NULL THEN 'Open' ELSE 'Resolved' END AS status,
       c.decision, c.resolution_reason,
       a.reviewer, a.resolved_at
FROM monitor.review_case AS c
LEFT JOIN monitor.resolution_audit AS a USING (case_id);
