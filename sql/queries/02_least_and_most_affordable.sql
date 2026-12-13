-- Question: which kommuner are least and most affordable in the latest year?
-- SQL: two window functions in one pass, QUALIFY to keep the extremes.
-- README (2024): least affordable Lidingö, Danderyd, Solna; most affordable Åsele, Sorsele, Ragunda.
SELECT CASE WHEN least_rank <= 5 THEN 'least affordable' ELSE 'most affordable' END AS side,
       region_name,
       round(version_c, 1) AS pct_of_income,
       rank_c
FROM (
    SELECT *,
           ROW_NUMBER() OVER (ORDER BY version_c DESC) AS least_rank,
           ROW_NUMBER() OVER (ORDER BY version_c ASC)  AS most_rank
    FROM kommun_index
    WHERE year = (SELECT max(year) FROM kommun_index)
)
WHERE least_rank <= 5 OR most_rank <= 5
ORDER BY version_c DESC;
