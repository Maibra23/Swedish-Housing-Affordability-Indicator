-- Question: how are the strained kommuner spread over the 21 län?
-- SQL: join to the lan lookup, GROUP BY ROLLUP for a national total row.
SELECT coalesce(l.lan_name, 'Riket')                    AS lan,
       count(*)                                         AS kommuner,
       count(*) FILTER (WHERE k.risk_c = 'hog')         AS hog_risk,
       round(median(k.version_c), 1)                    AS median_pct_of_income,
       round(max(k.version_c), 1)                       AS max_pct_of_income
FROM kommun_index k
JOIN lan l USING (lan_code)
WHERE k.year = (SELECT max(year) FROM kommun_index)
GROUP BY ROLLUP (l.lan_name)
ORDER BY l.lan_name NULLS LAST;
