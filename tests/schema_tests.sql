-- Each query should return 0 rows if the test passes.
-- name: unique_transaction_id
SELECT transaction_id, COUNT(*) c FROM stg_transactions GROUP BY transaction_id HAVING c > 1;

-- name: not_null_account_id_on_transactions
SELECT * FROM stg_transactions WHERE account_id IS NULL;

-- name: not_null_client_id_on_accounts
SELECT * FROM stg_accounts WHERE client_id IS NULL;

-- name: relationships_accounts_to_clients
SELECT a.account_id FROM stg_accounts a
LEFT JOIN stg_clients c ON a.client_id = c.client_id
WHERE c.client_id IS NULL;

-- name: relationships_transactions_to_accounts
SELECT t.transaction_id FROM stg_transactions t
LEFT JOIN stg_accounts a ON t.account_id = a.account_id
WHERE a.account_id IS NULL;

-- name: accepted_values_txn_type
SELECT DISTINCT txn_type FROM stg_transactions
WHERE txn_type NOT IN ('deposit','withdrawal','fee','dividend');
