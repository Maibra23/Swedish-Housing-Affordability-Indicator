"""Two municipalities, the same year, the same assumptions.

Nothing here computes an index or a saving time of its own. The figures come
from the committed panel and from `kontantinsats.engine`, the same engine
Sida 04 calls, so a number on this page and the same number on that one
cannot disagree. This module's whole job is to put two of them side by side
and say which is which.

The assumptions are fixed rather than offered as controls: the baseline
regime, a 10 % savings rate, two median earners and the bank margin SCB
observed that year. A comparison is only worth reading if both sides are
computed the same way, and a page of sliders invites changing one side.
Sida 04 is where the assumptions are a question; here they are a constant.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.indices.price_certainty import is_thin
from src.kontantinsats.engine import BASELINE_REGIME, apply_regime
from src.kontantinsats.income import household_income
from src.kontantinsats.margin import default_margin_pp

#: The household this page models. Two median earners, saving a tenth.
EARNERS = 2
SAVINGS_RATE = 0.10


@dataclass(frozen=True)
class Side:
    """One municipality's figures for the selected year."""

    name: str
    region_code: str
    year: int
    price: float
    individual_income: float
    household_income: float
    cost_share: float
    rank: int
    rank_of: int
    risk: str
    required_cash: float
    years_to_save: float
    monthly_total: float
    n_sales: float | None
    price_is_thin: bool


def _row(ranked: pd.DataFrame, name: str, year: int) -> pd.Series:
    match = ranked[(ranked["region_name"] == name) & (ranked["year"] == year)]
    if match.empty:
        raise KeyError(f"{name} has no row for {year}")
    return match.iloc[0]


def build_side(ranked: pd.DataFrame, name: str, year: int) -> Side:
    """Every figure the comparison shows, for one municipality.

    `ranked` is the committed artifact, so the price, income, cost share and
    rank are read rather than recomputed. Only the down payment and the saving
    time are calculated, and those go through the regime engine.
    """
    row = _row(ranked, name, year)
    of_year = ranked[ranked["year"] == year]

    price = float(row["transaction_price_sek"])
    individual = float(row["median_income"])
    income = household_income(individual, EARNERS)
    rate = float(row["policy_rate"]) / 100.0
    margin = default_margin_pp(int(year)) / 100.0

    result = apply_regime(
        price, income, rate, BASELINE_REGIME,
        savings_rate=SAVINGS_RATE, bank_margin=margin,
    )
    n_sales = row.get("n_sales")
    return Side(
        name=name,
        region_code=str(row["region_code"]),
        year=int(year),
        price=price,
        individual_income=individual,
        household_income=income,
        cost_share=float(row["version_c"]),
        rank=int(row["rank_c"]),
        rank_of=int(len(of_year)),
        risk=str(row["risk_c"]),
        required_cash=float(result["required_cash"]),
        years_to_save=float(result["years_to_save"]),
        monthly_total=float(result["monthly_total"]),
        n_sales=None if pd.isna(n_sales) else float(n_sales),
        price_is_thin=is_thin(n_sales),
    )


def rank_history(ranked: pd.DataFrame, names: list[str]) -> pd.DataFrame:
    """Rank by year for each municipality, long form, ready to plot.

    Rank rather than index level, because rank is the comparison this page is
    about: two municipalities can both grow more expensive while one overtakes
    the other, and a chart of levels hides exactly that.
    """
    sub = ranked[ranked["region_name"].isin(names)]
    return sub[["region_name", "year", "rank_c", "version_c"]].sort_values(
        ["region_name", "year"]
    )
