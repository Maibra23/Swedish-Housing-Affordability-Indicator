-- Question: where has affordability worsened most since the first year?
-- SQL: FIRST_VALUE and LAST_VALUE windows over each kommun's series.
WITH series AS (
    SELECT region_name, lan_code, year, version_c,
           FIRST_VALUE(version_c) OVER w AS first_value,
           LAST_VALUE(version_c)  OVER w AS last_value
    FROM kommun_index
    WINDOW w AS (PARTITION BY region_code ORDER BY year
                 ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)
)
SELECT DISTINCT region_name, l.lan_name,
       round(first_value, 1)              AS pct_first_year,
       round(last_value, 1)               AS pct_last_year,
       round(last_value - first_value, 1) AS change_pp
FROM series
JOIN lan l USING (lan_code)
ORDER BY change_pp DESC
LIMIT 15;
