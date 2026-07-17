DROP TABLE IF EXISTS dim_clients;
CREATE TABLE dim_clients AS
SELECT
    c.client_id,
    c.client_name_raw AS client_name,
    c.state,
    c.signup_date,
    c.is_missing_email,
    a.advisor_id,
    a.advisor_name,
    a.region AS advisor_region
FROM stg_clients c
LEFT JOIN stg_advisors a ON c.advisor_id = a.advisor_id;
