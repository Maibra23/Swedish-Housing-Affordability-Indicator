"""The blueprint section of Sida 04: the house to scale for the current selection."""

from __future__ import annotations

import math

import pandas as pd
import streamlit as st

from src.kontantinsats.sections import Context
from src.ui.components import format_sek
from src.ui.labels import L
from src.ui.ritning import price_drawing


def render_ritning(ctx: Context, municipal_year: pd.DataFrame) -> None:
    """Draw price and down payment on one fixed scale per year.

    The scale ends at the highest småhus price in the panel that year, rounded up to
    a whole million, so switching kommun changes the house and never the ruler.
    """
    top = max(float(municipal_year["transaction_price_sek"].max()), float(ctx.price))
    down = float(ctx.baseline["required_cash"])
    share = f"{down / float(ctx.price) * 100:.0f}"
    st.markdown(
        price_drawing(
            price=float(ctx.price),
            down_payment=down,
            scale_max=math.ceil(top / 1_000_000) * 1_000_000,
            price_label=f"{format_sek(ctx.price)} SEK",
            price_sub=L("ki.ritning_pris"),
            down_label=f"{format_sek(down)} SEK",
            down_sub=L("ki.ritning_insats", v0=share),
            tick_unit=L("ki.ritning_skala"),
            aria_label=L("ki.ritning_alt", v0=ctx.selected_name, v1=format_sek(ctx.price), v2=format_sek(down)),
        ),
        unsafe_allow_html=True,
    )
