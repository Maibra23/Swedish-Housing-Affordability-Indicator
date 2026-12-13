-- Question: where could each län be in 2025 under low, current and stress mortgage rates?
-- SQL: PIVOT of the scenario column, joined to län names.
-- README: Stockholms län projects to 21,8 / 35,5 / 44,0 in 2025.
PIVOT (
    SELECT l.lan_name, p.target_year, p.scenario, round(p.version_c, 1) AS pct_of_income
    FROM projection p
    JOIN lan l USING (lan_code)
    WHERE p.target_year = 2025
)
ON scenario IN ('low', 'current', 'high')
USING first(pct_of_income)
ORDER BY high DESC;
