"""The strings a map tooltip shows, built once per municipality.

Split from `choropleth.py` when that file reached the project's 400-line
limit. It is a clean seam: everything here is formatting, with no Folium
and no geometry, so what a reader sees on hover can be checked without
rendering a map.
"""

from __future__ import annotations

import pandas as pd

from src.indices.price_certainty import is_thin
from src.ui.labels import L

#: Narrow no-break space, the panel's thousands separator.
NBSP = " "


def tooltip_rows(
    data: pd.DataFrame, *, value_col: str, risk_col: str, name_col: str
) -> dict[str, dict]:
    """Pre-format every figure the tooltip shows, keyed by municipality code."""
    risk_labels = {"lag": "Låg", "medel": "Medel", "hog": "Hög"}

    # Build per-code lookup with pre-formatted display strings
    sub = data.copy()
    sub["_code"] = sub["region_code"].astype(str).str.zfill(4)

    data_dict: dict[str, dict] = {}
    for _, row in sub.iterrows():
        code = str(row["_code"])
        z_val = float(row.get(value_col, 0))
        vc = float(row.get("version_c", 0))
        rank = row.get("rank_c", "—")
        risk = str(row.get(risk_col, "medel"))
        price = float(row.get("transaction_price_sek", 0))
        income = float(row.get("median_income", 0))
        unemp = float(row.get("unemployment_rate", 0))

        data_dict[code] = {
            "kommun_name": str(row.get(name_col, "") or "").strip(),
            "z_score": z_val,
            "risk_class": risk_labels.get(risk, risk),
            "z_fmt": f"{z_val:+.2f}".replace(".", ","),
            "shai_fmt": f"{vc:.1f}".replace(".", ","),
            "rank_fmt": f"{rank} / {len(sub)}" if rank != "—" else "—",
            "price_fmt": f"{int(price):,}".replace(",", "\u202f") + " SEK",
            "thin": is_thin(row.get("n_sales")),
            "sales_fmt": (
                L("pc.v0_salda_smahus", v0=f"{int(row['n_sales']):,}".replace(",", NBSP))
                if not pd.isna(row.get("n_sales"))
                else "—"
            ),
            "income_fmt": f"{int(income):,}".replace(",", "\u202f") + " SEK",
            "unemp_fmt": f"{unemp:.1f}".replace(".", ",") + " %",
        }
    return data_dict
