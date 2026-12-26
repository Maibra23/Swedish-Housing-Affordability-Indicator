"""The three SCB housing-price fetchers, and the count behind the first.

Split from `scb_client.py` when that file reached the project's 400-line
limit. They belong together for a better reason than size: all three read
BO0501, two of them read the very same table with different content codes,
and the mean price and its sales count have to be fetched with identical
filters or they stop describing the same sales.

`scb_client` re-exports all three, so every existing caller is unaffected.
"""

from __future__ import annotations

import logging

import pandas as pd

from src.data.pxweb import (
    _cache_is_fresh,
    _cache_path,
    _chunked_fetch,
    _get_table_metadata,
    _save_and_return,
)

logger = logging.getLogger(__name__)


def fetch_transaction_price(force: bool = False) -> pd.DataFrame:
    """Mean transaction price in SEK for småhus, municipal + county level, annual.

    The content code publishes *köpeskilling, medelvärde*, an arithmetic mean, so a
    few large sales can move it. This docstring said "median" until 2026-09-21
    while quoting the averaging content code two lines below; the UI said it too.

    Source: SCB BO0501 — FastprisSHRegionAr
    Content code: BO0501C2 (Purchase price, average in 1 000 SEK)
    Property type: 220 (permanent small house / permanentbostad ej tomträtt)
    Coverage: All 312 regions (290 muni + 21 county + 1 national), annual, 1981–2024
    """
    cache = _cache_path("BO0501_transaction_price")
    if not force and _cache_is_fresh(cache):
        logger.info("Using cached %s", cache)
        return pd.read_parquet(cache)

    table_path = "BO/BO0501/BO0501B/FastprisSHRegionAr"
    meta = _get_table_metadata(table_path)
    variables = meta["variables"]

    overrides: dict[str, list[str]] = {
        "Fastighetstyp": ["220"],      # permanentbostad (ej tomträtt)
        "ContentsCode": ["BO0501C2"],  # Purchase price, average in 1 000 SEK
    }

    df = _chunked_fetch(table_path, variables, overrides, chunk_var="Region")
    return _save_and_return(df, "BO0501_transaction_price")


def fetch_sales_count(force: bool = False) -> pd.DataFrame:
    """How many small houses were sold, per region and year.

    The denominator behind :func:`fetch_transaction_price`. Same table, same
    property type, same regions: the mean price published for a municipality
    is the mean of exactly this many sales, so the two can be read together
    without any matching assumption.

    It matters because the mean is a sample. Removing each year's national
    move, a municipality's own price wobble runs at about 17 % a year where
    fewer than 20 houses change hands and about 4 % where more than 200 do,
    and the fall between those tracks 1/sqrt(n) closely enough that sampling
    noise, not local volatility, is what the thin end is measuring.

    Source: SCB BO0501 — FastprisSHRegionAr
    Content code: BO0501C1 (Antal)
    Property type: 220 (permanent small house / permanentbostad ej tomträtt)
    Coverage: all 312 regions, annual. No municipality-year in the index
    period is missing, and none is below 10: SCB does not appear to publish a
    smaller count.
    """
    cache = _cache_path("BO0501_sales_count")
    if not force and _cache_is_fresh(cache):
        logger.info("Using cached %s", cache)
        return pd.read_parquet(cache)

    table_path = "BO/BO0501/BO0501B/FastprisSHRegionAr"
    meta = _get_table_metadata(table_path)

    overrides: dict[str, list[str]] = {
        "Fastighetstyp": ["220"],      # permanentbostad (ej tomträtt)
        "ContentsCode": ["BO0501C1"],  # Antal
    }

    df = _chunked_fetch(table_path, meta["variables"], overrides, chunk_var="Region")
    return _save_and_return(df, "BO0501_sales_count")


def fetch_bostadsratt_price(force: bool = False) -> pd.DataFrame:
    """Mean transaction price in SEK for bostadsrätter (housing co-op apartments),
    county + national level, annual.

    Source: SCB BO0501C — Bostadsrätter
    Table: BO/BO0501/BO0501C/FastprisBRFRegionAr
    Content code: BO0501R7 — Medelpris i tkr (mean purchase price in thousands SEK).

    Coverage: 21 counties (01–25) + national (00). No municipality-level data exists
    in SCB for bostadsrätt prices — all municipalities receive their county's value
    as a fallback (see build_panel._clean_bostadsratt_price). Annual series 2000–present.

    This is the apartment analog of `fetch_transaction_price()` (which covers only
    småhus / Fastighetstyp 220). Adding it addresses audit finding F11 — the villa
    price used in affordability computations overstates typical first-time buyer
    costs in urban municipalities.
    """
    cache = _cache_path("BO0501C_bostadsratt_price")
    if not force and _cache_is_fresh(cache):
        logger.info("Using cached %s", cache)
        return pd.read_parquet(cache)

    table_path = "BO/BO0501/BO0501C/FastprisBRFRegionAr"
    meta = _get_table_metadata(table_path)
    variables = meta["variables"]

    # BO0501R7 = Medelpris i tkr (mean price). Fixed content code — no scanning needed.
    overrides: dict[str, list[str]] = {"ContentsCode": ["BO0501R7"]}

    df = _chunked_fetch(table_path, variables, overrides, chunk_var="Region")
    return _save_and_return(df, "BO0501C_bostadsratt_price")
