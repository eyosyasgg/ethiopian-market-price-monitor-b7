REVOKE ALL ON ALL FUNCTIONS IN SCHEMA monitor FROM PUBLIC;
GRANT USAGE ON SCHEMA monitor TO price_analyst, price_reviewer, price_importer;
GRANT SELECT ON market, commodity, monthly_prices, monthly_summary, case_history TO price_analyst;
GRANT SELECT ON review_queue TO price_reviewer;
GRANT EXECUTE ON FUNCTION file_case(bigint, text, text), resolve_case(bigint, text, text) TO price_reviewer;
GRANT SELECT, INSERT ON market, commodity, observation, import_run, import_rejection TO price_importer;
GRANT EXECUTE ON FUNCTION refresh_summary() TO price_importer;
