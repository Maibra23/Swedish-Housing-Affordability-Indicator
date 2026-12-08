-- Question: how affordable is housing across Sweden each year?
-- SQL: GROUP BY with FILTER aggregates.
-- README (2024): mean index 16,3 % of income, 84 of 290 kommuner hög risk, mean K/T 1,40.
SELECT year,
       count(*)                                      AS kommuner,
       round(avg(version_c), 1)                      AS mean_index_pct_of_income,
       round(median(version_c), 1)                   AS median_index_pct_of_income,
       count(*) FILTER (WHERE risk_c = 'hog')        AS hog_risk,
       round(avg(kt_ratio), 2)                       AS mean_kt_ratio
FROM kommun_index
GROUP BY year
ORDER BY year;
