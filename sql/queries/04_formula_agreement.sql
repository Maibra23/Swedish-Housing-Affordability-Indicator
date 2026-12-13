-- Question: does the macro formula (B) classify kommuner the same way as the cash flow formula (C)?
-- SQL: cross tabulation with PIVOT.
-- README (2024): C classes 84 hög and B 57; B disagrees with C for 73 of 290.
PIVOT (
    SELECT risk_label(risk_c) AS class_c, risk_label(risk_b) AS class_b
    FROM kommun_index
    WHERE year = (SELECT max(year) FROM kommun_index)
)
ON class_b IN ('Hög', 'Medel', 'Låg')
USING count(*)
GROUP BY class_c
ORDER BY class_c;
