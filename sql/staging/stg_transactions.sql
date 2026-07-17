-- stg_transactions: dedupe on natural key, cast amount (nulls -> 0 with a flag
-- rather than silently dropping, so downstream users can decide how to treat them)
DROP TABLE IF EXISTS stg_transactions;
CREATE TABLE stg_transactions AS
SELECT
    transaction_id,
    account_id,
    txn_date,
    txn_type,
    amount,
    is_amount_missing
FROM (
    SELECT
        CAST(transaction_id AS INTEGER) AS transaction_id,
        CAST(account_id AS INTEGER)     AS account_id,
        DATE(txn_date)                  AS txn_date,
        LOWER(TRIM(txn_type))           AS txn_type,
        CASE WHEN NULLIF(TRIM(amount), '') IS NULL THEN 0.0
             ELSE CAST(amount AS REAL) END AS amount,
        CASE WHEN NULLIF(TRIM(amount), '') IS NULL THEN 1 ELSE 0 END AS is_amount_missing,
        ROW_NUMBER() OVER (PARTITION BY transaction_id ORDER BY rowid) AS rn
    FROM raw_transactions
)
WHERE rn = 1;  -- drop the injected duplicate rows, keep first occurrence
