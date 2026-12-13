-- Question: how much larger is the full cash flow (C) than gross interest alone (A)?
-- SQL: ratio of aggregates per year, plus the number of kommuner whose classes differ.
-- README (2024): Version C is 1,17 times Version A, and A ranks identically to C.
SELECT year,
       round(avg(version_c) / avg(version_a), 2)          AS c_over_a,
       count(*) FILTER (WHERE risk_a <> risk_c)            AS class_differences,
       count(*) FILTER (WHERE risk_b <> risk_c)            AS b_vs_c_disagreements
FROM kommun_index
GROUP BY year
ORDER BY year;
