-- stg_clients: standardize name casing, flag missing emails, cast keys/dates
DROP TABLE IF EXISTS stg_clients;
CREATE TABLE stg_clients AS
SELECT
    CAST(client_id AS INTEGER)   AS client_id,
    -- Title-case names that came in as ALL CAPS from the source system
    (SUBSTR(client_name,1,1) || LOWER(SUBSTR(client_name,2))) AS client_name_raw,
    CAST(advisor_id AS INTEGER)  AS advisor_id,
    UPPER(TRIM(state))           AS state,
    DATE(signup_date)            AS signup_date,
    NULLIF(TRIM(email), '')      AS email,
    CASE WHEN NULLIF(TRIM(email), '') IS NULL THEN 1 ELSE 0 END AS is_missing_email
FROM raw_clients;
-- placeholder edit to simulate a PR

-- placeholder edit to simulate a PR: adds a data-quality flag
