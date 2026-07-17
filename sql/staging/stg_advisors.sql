-- stg_advisors: light cleaning/casting, one row per source row, no business logic
DROP TABLE IF EXISTS stg_advisors;
CREATE TABLE stg_advisors AS
SELECT
    CAST(advisor_id AS INTEGER) AS advisor_id,
    TRIM(advisor_name)          AS advisor_name,
    UPPER(TRIM(region))         AS region,
    DATE(hire_date)             AS hire_date
FROM raw_advisors;
