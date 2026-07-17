-- stg_accounts: cast types, standardize status
DROP TABLE IF EXISTS stg_accounts;
CREATE TABLE stg_accounts AS
SELECT
    CAST(account_id AS INTEGER) AS account_id,
    CAST(client_id AS INTEGER)  AS client_id,
    TRIM(account_type)          AS account_type,
    DATE(open_date)             AS open_date,
    LOWER(TRIM(status))         AS status,
    CAST(balance AS REAL)       AS balance
FROM raw_accounts;
