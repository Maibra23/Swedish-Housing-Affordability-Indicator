"""Every price join in one place: small houses, their sales count, apartments.

Split from `build_panel.py` when that file reached the project's 400-line
limit, and grouped this way because the three belong to one decision. The
small-house price falls back to the county when a municipality has none;
the sales count must then stay empty, because a county's transactions say
nothing about how firmly one municipality's own mean is established; and
the apartment price is county-level for everyone, since SCB publishes it
no finer. Keeping them apart invited the fallbacks drifting out of step.
"""

from __future__ import annotations

import pandas as pd

from src.data.clean_sources import forward_fill_flagged


def merge_prices(
    panel: pd.DataFrame,
    *,
    txn_price: pd.DataFrame,
    sales: pd.DataFrame | None,
    br_price: pd.DataFrame | None,
    municipalities: object,
    counties: object,
) -> pd.DataFrame:
    """Attach the small-house price, its sales count and the apartment price."""
    # --- Merge transaction price (BO0501C2, SEK level) ---
    muni_txn = txn_price[txn_price["region_code"].isin(municipalities)].copy()
    panel = panel.merge(
        muni_txn[["region_code", "year", "transaction_price_sek"]],
        on=["region_code", "year"], how="left",
    )
    # County-level fallback for municipalities without native transaction price
    county_txn = txn_price[txn_price["region_code"].isin(counties)].copy()
    county_txn = county_txn.rename(columns={
        "region_code": "lan_code",
        "transaction_price_sek": "txn_price_county",
    })
    panel = panel.merge(county_txn[["lan_code", "year", "txn_price_county"]],
                        on=["lan_code", "year"], how="left")
    panel["has_native_price"] = panel["transaction_price_sek"].notna()
    panel["transaction_price_sek"] = panel["transaction_price_sek"].fillna(
        panel["txn_price_county"]
    )
    panel.drop(columns=["txn_price_county"], inplace=True)

    # --- Merge the sales count behind that price (BO0501C1) ---
    # Municipal only, deliberately. Where the price fell back to the county
    # the count must stay empty: a county's sales say nothing about how firmly
    # one municipality's own figure is established, and filling it would make
    # a borrowed price look better evidenced than a native one.
    if sales is not None:
        muni_sales = sales[sales["region_code"].isin(municipalities)]
        panel = panel.merge(
            muni_sales[["region_code", "year", "n_sales"]],
            on=["region_code", "year"], how="left",
        )
        panel.loc[~panel["has_native_price"], "n_sales"] = pd.NA

    # --- Merge bostadsrätt (apartment) transaction price — county level (F11 mitigation) ---
    # SCB BO0501C only publishes county-level data. Every municipality inherits
    # its county's mean bostadsrätt price; no municipality-specific data exists.
    if br_price is not None:
        county_br = br_price[br_price["region_code"].isin(counties)].copy()
        county_br = county_br.rename(columns={"region_code": "lan_code"})
        panel = panel.merge(
            county_br[["lan_code", "year", "bostadsratt_price_sek"]],
            on=["lan_code", "year"], how="left",
        )
        # Forward-fill BR prices into imputed years (data lags like income)
        panel = forward_fill_flagged(panel.sort_values(["region_code", "year"]), "region_code")
    else:
        panel = panel.assign(bostadsratt_price_sek=np.nan, is_filled_bostadsratt_price=False)
    return panel
