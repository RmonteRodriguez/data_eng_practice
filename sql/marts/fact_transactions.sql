DROP TABLE IF EXISTS fact_transactions;
CREATE TABLE fact_transactions AS
SELECT
    t.transaction_id,
    t.txn_date,
    t.txn_type,
    t.amount,
    t.is_amount_missing,
    acc.account_id,
    acc.account_type,
    acc.status AS account_status,
    acc.client_id,
    dc.advisor_id,
    dc.advisor_name,
    dc.state
FROM stg_transactions t
JOIN stg_accounts acc ON t.account_id = acc.account_id
JOIN dim_clients dc ON acc.client_id = dc.client_id;
