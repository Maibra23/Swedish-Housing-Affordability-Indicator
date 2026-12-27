"""The sales count behind each mean price, and the line drawn through it.

F19. Every price in the panel is an arithmetic mean, and in a municipality
where eighteen houses changed hands the mean is a small sample. The count SCB
publishes beside it (BO0501C1) is what lets a reader tell the two cases apart,
so these tests pin the count's presence, the threshold's derivation and the
one place it must not be used.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.indices.price_certainty import MIN_SALES, SALES_COLUMN, is_thin, thin_mask

PANEL = "data/processed/affordability_ranked.parquet"


@pytest.fixture(scope="module")
def ranked() -> pd.DataFrame:
    return pd.read_parquet(PANEL)


def test_the_panel_carries_a_count_for_every_municipality_year(ranked: pd.DataFrame) -> None:
    """A caveat that is missing where it is needed is worse than none."""
    assert SALES_COLUMN in ranked.columns
    missing = ranked[ranked[SALES_COLUMN].isna()]
    assert missing.empty, (
        f"{len(missing)} municipality-years in the index period have no sales count"
    )


def test_no_count_is_below_what_scb_publishes(ranked: pd.DataFrame) -> None:
    """SCB does not appear to publish a count under ten; a zero would be a parsing bug."""
    assert ranked[SALES_COLUMN].min() >= 10


def test_the_threshold_catches_the_thin_tail_and_not_the_panel(ranked: pd.DataFrame) -> None:
    """A flag on one year in nine stops being read; this one lands on one in twenty-seven.

    The numbers are asserted rather than described so that a refresh which
    changes the shape of the tail fails here and the threshold is revisited
    instead of quietly meaning something else.
    """
    thin = thin_mask(ranked)
    share = thin.mean()
    assert 0.02 <= share <= 0.06, f"{share:.1%} of municipality-years flagged"
    assert 10 <= ranked.loc[thin, "region_name"].nunique() <= 25


def test_a_thin_price_really_is_noisier(ranked: pd.DataFrame) -> None:
    """The threshold's whole justification, measured from the panel itself.

    Year-on-year log change in price, with each year's national median move
    removed so what remains is the municipality's own wobble. If thin
    municipalities were not measurably noisier, the flag would be decoration.
    """
    df = ranked[["region_code", "year", "transaction_price_sek", SALES_COLUMN]].dropna()
    df = df.sort_values(["region_code", "year"]).copy()
    df["dlog"] = df.groupby("region_code")["transaction_price_sek"].transform(
        lambda s: np.log(s).diff()
    )
    df = df.dropna(subset=["dlog"])
    df["resid"] = df["dlog"] - df.groupby("year")["dlog"].transform("median")

    thin = df[df[SALES_COLUMN] < MIN_SALES]["resid"].std()
    thick = df[df[SALES_COLUMN] >= MIN_SALES]["resid"].std()
    assert thin > thick * 1.5, (
        f"thin municipalities wobble {thin:.1%} against {thick:.1%}, "
        "which does not justify flagging them"
    )


def test_the_wobble_falls_with_the_square_root_of_the_count(ranked: pd.DataFrame) -> None:
    """Sampling noise, not local volatility, is what the thin end measures.

    If the spread were real local volatility it would not shrink as more
    houses are sold. Comparing the thinnest band with the thickest, the ratio
    of wobbles should sit near the ratio of 1/sqrt(n). Loose bounds: this is
    pinning a shape, not fitting a model.
    """
    df = ranked[["region_code", "year", "transaction_price_sek", SALES_COLUMN]].dropna()
    df = df.sort_values(["region_code", "year"]).copy()
    df["dlog"] = df.groupby("region_code")["transaction_price_sek"].transform(
        lambda s: np.log(s).diff()
    )
    df = df.dropna(subset=["dlog"])
    df["resid"] = df["dlog"] - df.groupby("year")["dlog"].transform("median")

    lo = df[df[SALES_COLUMN] < 25]
    hi = df[df[SALES_COLUMN] >= 200]
    observed = lo["resid"].std() / hi["resid"].std()
    predicted = (hi[SALES_COLUMN].median() / lo[SALES_COLUMN].median()) ** 0.5
    assert 0.5 * predicted <= observed <= 1.5 * predicted, (
        f"wobble ratio {observed:.2f} against the {predicted:.2f} that 1/sqrt(n) predicts"
    )


def test_a_borrowed_county_price_carries_no_count() -> None:
    """A county's sales say nothing about one municipality's own figure.

    Filling the count from the county would make an inherited price look
    better evidenced than a native one, which is backwards.
    """
    panel = pd.read_parquet("data/processed/panel_municipal.parquet")
    borrowed = panel[~panel["has_native_price"].astype(bool)]
    assert not borrowed.empty, "no borrowed prices left; this guard has nothing to watch"
    assert borrowed[SALES_COLUMN].isna().all()


def test_a_missing_count_is_not_called_thin() -> None:
    """Absent is not the same as few, and the pages say different things about each."""
    assert is_thin(None) is False
    assert is_thin(float("nan")) is False
    assert is_thin(pd.NA) is False
    assert is_thin(MIN_SALES) is False
    assert is_thin(MIN_SALES - 1) is True


def test_thin_mask_is_all_false_without_the_column() -> None:
    """A panel built before the count existed must still render, unflagged."""
    frame = pd.DataFrame({"region_code": ["0180"], "year": [2024]})
    assert thin_mask(frame).tolist() == [False]


def test_the_count_is_never_used_as_a_weight() -> None:
    """Weighting by sales would turn a comparison into a national aggregate.

    Stockholm sells sixty houses for every one in Dorotea. An index weighted
    that way would stop answering "how strained is this municipality" and
    start answering "how strained is the average transaction", which is a
    different question and not the one any page asks.
    """
    import pathlib

    offenders = []
    for path in sorted(pathlib.Path("src/indices").glob("*.py")):
        if path.name == "price_certainty.py":
            continue
        text = path.read_text(encoding="utf-8")
        if SALES_COLUMN in text:
            offenders.append(path.name)
    assert not offenders, f"the index layer reads the sales count: {offenders}"
