-- Question: how closely does the national index follow the mortgage rate?
-- SQL: LAG for yearly changes, corr() as a window over the whole series.
SELECT year,
       round(mortgage_rate, 2)                                AS mortgage_rate,
       round(version_c, 1)                                    AS national_pct_of_income,
       round(mortgage_rate - LAG(mortgage_rate) OVER (ORDER BY year), 2) AS rate_change_pp,
       round(version_c - LAG(version_c) OVER (ORDER BY year), 1)         AS index_change_pp,
       round(corr(mortgage_rate, version_c) OVER (), 2)       AS correlation_over_period
FROM riket_index
ORDER BY year;
