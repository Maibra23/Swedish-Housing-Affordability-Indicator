"""The SQL layer must give the same answers as the Python engine and the README.

Each test runs one query from sql/queries against an in-memory DuckDB database
built from data/processed.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

duckdb = pytest.importorskip("duckdb")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sql"))
from build_database import connect, run_query  # noqa: E402


@pytest.fixture(scope="module")
def con():
    c = connect(":memory:")
    yield c
    c.close()


@pytest.fixture(scope="module")
def ranked() -> pd.DataFrame:
    return pd.read_parquet(ROOT / "data" / "processed" / "affordability_ranked.parquet")


def test_every_query_runs(con):
    for path in sorted((ROOT / "sql" / "queries").glob("*.sql")):
        assert run_query(con, path.stem) is not None, path.name


def test_national_summary_2024(con, ranked):
    row = run_query(con, "01_national_summary").set_index("year").loc[2024]
    latest = ranked[ranked["year"] == 2024]
    assert row["mean_index_pct_of_income"] == round(latest["version_c"].mean(), 1) == 16.3
    assert row["hog_risk"] == (latest["risk_c"] == "hog").sum() == 84
    assert row["mean_kt_ratio"] == 1.40


def test_extremes_match_readme(con):
    df = run_query(con, "02_least_and_most_affordable")
    least = df[df["side"] == "least affordable"]["region_name"].tolist()[:3]
    most = df[df["side"] == "most affordable"].sort_values("rank_c")["region_name"].tolist()[:3]
    assert least == ["Lidingö", "Danderyd", "Solna"]
    assert most == ["Åsele", "Sorsele", "Ragunda"]


def test_stockholm_2024(con):
    row = run_query(con, "03_kommun_history").set_index("year").loc[2024]
    assert (row["pct_of_income"], row["median_income"], row["kt_ratio"]) == (44.2, 413600, 1.23)


def test_formula_agreement(con, ranked):
    df = run_query(con, "04_formula_agreement").set_index("class_c")
    latest = ranked[ranked["year"] == 2024]
    assert df["Hög"].sum() == (latest["risk_b"] == "hog").sum() == 57
    disagreements = df.to_numpy().sum() - sum(df.loc[c, c] for c in ("Hög", "Medel", "Låg"))
    assert disagreements == (latest["risk_b"] != latest["risk_c"]).sum() == 73


def test_cash_flow_over_bank_2024(con):
    row = run_query(con, "05_cash_flow_vs_bank").set_index("year").loc[2024]
    assert row["c_over_a"] == 1.17
    assert row["class_differences"] == 0


def test_lan_rollup_total_equals_national(con):
    df = run_query(con, "07_lan_summary").set_index("lan")
    assert df.loc["Riket", "kommuner"] == 290
    assert df.drop("Riket")["hog_risk"].sum() == df.loc["Riket", "hog_risk"] == 84


def test_stockholms_lan_projection(con):
    row = run_query(con, "08_projection_scenarios").set_index("lan_name").loc["Stockholms län"]
    assert (row["low"], row["current"], row["high"]) == (21.8, 35.5, 44.0)


def test_panel_is_complete(con):
    df = run_query(con, "10_data_quality")
    assert (df["kommuner"] == 290).all()
    assert (df["duplicate_rows"] == 0).all()
    assert (df["missing_index"] == 0).all()
