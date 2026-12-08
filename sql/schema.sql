-- SHAI database schema for DuckDB.
-- Run from the repository root:  duckdb data/shai.duckdb < sql/schema.sql
-- or:                            python sql/build_database.py
-- The Parquet files in data/processed are the single source of truth; the
-- database is a rebuildable copy, so it is git-ignored.

-- Index values, ranks and risk classes per kommun and year (2014 to 2024).
CREATE OR REPLACE TABLE kommun_index AS
SELECT * FROM read_parquet('data/processed/affordability_ranked.parquet');

-- The input panel before the index is computed (longer history).
CREATE OR REPLACE TABLE kommun_panel AS
SELECT * FROM read_parquet('data/processed/panel_municipal.parquet');

CREATE OR REPLACE TABLE lan_index AS
SELECT * FROM read_parquet('data/processed/affordability_county.parquet');

CREATE OR REPLACE TABLE riket_index AS
SELECT * FROM read_parquet('data/processed/affordability_national.parquet');

-- Projection to 2030 per län under three mortgage rate scenarios.
CREATE OR REPLACE TABLE projection AS
SELECT * FROM read_parquet('data/processed/projection.parquet');

-- Lookup tables, so names are stored once.
CREATE OR REPLACE TABLE lan AS
SELECT DISTINCT lan_code, region_name AS lan_name FROM lan_index;

CREATE OR REPLACE TABLE kommun AS
SELECT DISTINCT region_code AS kommun_code, region_name AS kommun_name, lan_code
FROM kommun_index;

-- Readable class labels: the data stores ASCII codes (hog, medel, lag).
CREATE OR REPLACE MACRO risk_label(code) AS
    CASE code WHEN 'hog' THEN 'Hög' WHEN 'medel' THEN 'Medel' WHEN 'lag' THEN 'Låg' END;
