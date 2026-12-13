-- Question: how much of the index rests on imputed or filled inputs?
-- SQL: FILTER aggregates turned into shares.
SELECT year,
       count(*)                                                        AS kommuner,
       count(*) - count(DISTINCT region_code)                          AS duplicate_rows,
       count(*) FILTER (WHERE version_c IS NULL)                       AS missing_index,
       round(100.0 * count(*) FILTER (WHERE is_imputed_income) / count(*), 1)   AS pct_imputed_income,
       round(100.0 * count(*) FILTER (WHERE NOT has_native_price) / count(*), 1) AS pct_price_not_native,
       round(100.0 * count(*) FILTER (WHERE NOT has_native_kt) / count(*), 1)    AS pct_kt_not_native
FROM kommun_index
GROUP BY year
ORDER BY year;
