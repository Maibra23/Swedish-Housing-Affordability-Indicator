-- Question: how has affordability developed in one kommun, year by year?
-- SQL: LAG window function for the change since the previous year.
-- README (2024): Stockholm 44,2 % of income, income 413 600 SEK, K/T 1,23.
SELECT region_name,
       year,
       round(version_c, 1)                                                   AS pct_of_income,
       round(version_c - LAG(version_c) OVER (PARTITION BY region_code ORDER BY year), 1) AS change_pp,
       median_income,
       round(kt_ratio, 2)                                                    AS kt_ratio,
       round(mortgage_rate, 2)                                               AS mortgage_rate,
       risk_label(risk_c)                                                    AS risk_class
FROM kommun_index
WHERE region_name = 'Stockholm'
ORDER BY year;
