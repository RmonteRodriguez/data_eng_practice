-- mart_advisor_performance: business-facing rollup ready for a BI tool
-- (this is what Power BI / Tableau would connect to)
DROP TABLE IF EXISTS mart_advisor_performance;
CREATE TABLE mart_advisor_performance AS
SELECT
    advisor_id,
    advisor_name,
    state,
    COUNT(DISTINCT client_id)                              AS client_count,
    COUNT(*)                                                AS txn_count,
    ROUND(SUM(CASE WHEN txn_type='deposit' THEN amount ELSE 0 END), 2)    AS total_deposits,
    ROUND(SUM(CASE WHEN txn_type='withdrawal' THEN amount ELSE 0 END), 2) AS total_withdrawals,
    ROUND(SUM(CASE WHEN txn_type='fee' THEN amount ELSE 0 END), 2)        AS total_fees,
    ROUND(SUM(amount), 2)                                   AS net_flow
FROM fact_transactions
GROUP BY advisor_id, advisor_name, state
ORDER BY net_flow DESC;
