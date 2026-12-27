"""Sida 07 — Jämför kommuner.

Two municipalities side by side for the selected year, on identical
assumptions, plus their ranks over the whole index period. Nothing is
computed here: the levels come from the committed panel and the down payment
and saving time from the same regime engine Sida 04 uses. See
`src/jamfor/compare.py` for why the assumptions are fixed rather than offered
as controls.
"""

import streamlit as st

from src.ui.labels import L
from src.ui.templates import T

st.set_page_config(
    page_title="SHAI · " + L("jf.sidtitel"),
    page_icon=None,
    layout="wide",
    initial_sidebar_state="auto",
    menu_items={"Get Help": None, "Report a bug": None},
)

import plotly.graph_objects as go

from src.indices.price_certainty import MIN_SALES
from src.jamfor.compare import SAVINGS_RATE, build_side, rank_history
from src.kontantinsats.margin import default_margin_pp
from src.provenance import n_kommuner
from src.ui.chart_theme import CHART_PALETTE, get_chart_layout
from src.ui.components import (
    card_header,
    footer_note,
    format_dec,
    format_pct,
    format_sek,
    format_swedish_int,
    page_title,
    risk_pill,
    vintage_badge,
)
from src.ui.css import inject_css
from src.ui.data import load as load_artifact
from src.ui.data_table import Column, render_table
from src.ui.sidebar import render_sidebar

inject_css()
selections = render_sidebar()
selected_year = selections["selected_year"]

ranked = load_artifact("affordability_ranked.parquet")
year_rows = ranked[ranked["year"] == selected_year]
names = sorted(year_rows["region_name"].unique())

page_title(
    L("jf.eyebrow"),
    L("jf.sidtitel"),
    L("jf.underrubrik"),
    year=selected_year,
)

# ── Pick two ─────────────────────────────────────────────────────────
# Opening pair: the two most populous municipalities of the year, read from
# the panel rather than named here. A literal place name in a page file is
# both inline copy and a hostage to the next municipal merger.
_biggest = (
    year_rows.sort_values("population", ascending=False)["region_name"].tolist()
    if "population" in year_rows.columns
    else names
)
_first, _second = (_biggest + names)[:2]

col_a, col_b = st.columns(2)
with col_a:
    name_a = st.selectbox(L("jf.valj_a"), names, index=names.index(_first), key="jf_a")
with col_b:
    name_b = st.selectbox(L("jf.valj_b"), names, index=names.index(_second), key="jf_b")

if name_a == name_b:
    st.info(L("jf.samma_kommun"))
    footer_note()
    st.stop()

a = build_side(ranked, name_a, selected_year)
b = build_side(ranked, name_b, selected_year)

st.caption(L("jf.antaganden", v0=selected_year))
for side in (a, b):
    if side.price_is_thin:
        st.caption(L("jf.osakert", v0=side.name, v1=MIN_SALES))

# ── The figures, one row per measure ─────────────────────────────────
def _rows() -> list[dict]:
    """One dict per measure. A table, not two KPI columns: the whole point is
    reading across, and a reader comparing two cards has to hold a number in
    their head while their eye travels."""
    pct = f"{SAVINGS_RATE * 100:.0f}"
    return [
        {"m": L("jf.medelpris"), "a": f"{format_sek(a.price)} SEK",
         "b": f"{format_sek(b.price)} SEK"},
        {"m": L("jf.underlag"),
         "a": "—" if a.n_sales is None else format_swedish_int(int(a.n_sales)),
         "b": "—" if b.n_sales is None else format_swedish_int(int(b.n_sales))},
        {"m": L("jf.medianinkomst"), "a": f"{format_sek(a.individual_income)} SEK",
         "b": f"{format_sek(b.individual_income)} SEK"},
        {"m": L("jf.hushallsinkomst"), "a": f"{format_sek(a.household_income)} SEK",
         "b": f"{format_sek(b.household_income)} SEK"},
        {"m": L("jf.kostnadsandel"), "a": format_pct(a.cost_share),
         "b": format_pct(b.cost_share)},
        {"m": L("jf.rang"), "a": f"{a.rank} / {a.rank_of}", "b": f"{b.rank} / {b.rank_of}"},
        {"m": L("jf.riskklass"), "a": risk_pill(a.risk), "b": risk_pill(b.risk)},
        {"m": L("jf.kontantinsats"), "a": f"{format_sek(a.required_cash)} SEK",
         "b": f"{format_sek(b.required_cash)} SEK"},
        {"m": L("jf.ar_att_spara"), "a": format_dec(a.years_to_save),
         "b": format_dec(b.years_to_save)},
        {"m": L("jf.manadskostnad"), "a": f"{format_sek(a.monthly_total)} SEK",
         "b": f"{format_sek(b.monthly_total)} SEK"},
    ] if pct else []


import pandas as pd  # noqa: E402  after set_page_config, like every page here

st.markdown(
    render_table(
        pd.DataFrame(_rows()),
        [
            Column(L("jf.nyckeltal"), lambda r: r["m"], kind="name"),
            Column(a.name, lambda r: r["a"], numeric=True),
            Column(b.name, lambda r: r["b"], numeric=True),
        ],
        title=L("jf.nyckeltal"),
        subtitle=f"{a.name} · {b.name} · {selected_year}",
        tag=L("jf.eyebrow").split("·")[-1].strip(),
    ),
    unsafe_allow_html=True,
)

# ── Rank over time ───────────────────────────────────────────────────
with st.container(border=True):
    st.markdown(
        card_header(
            L("jf.rang_rubrik"),
            L("jf.rang_underrubrik", v0=n_kommuner()),
            L("jf.rang_axel").upper(),
        ),
        unsafe_allow_html=True,
    )
    history = rank_history(ranked, [a.name, b.name])
    fig = go.Figure()
    for i, name in enumerate((a.name, b.name)):
        part = history[history["region_name"] == name]
        fig.add_trace(go.Scatter(
            x=part["year"], y=part["rank_c"], mode="lines+markers", name=name,
            line=dict(width=2.5, color=CHART_PALETTE[0 if i == 0 else 4]),
            marker=dict(size=6),
        ))
    layout = get_chart_layout(height=380)
    # Rank 1 is best, so the axis runs the other way: up means better here,
    # which is what a reader expects of a line that rises.
    layout["yaxis"] = {**layout.get("yaxis", {}),
                       "title": L("jf.rang_axel"), "autorange": "reversed"}
    layout["xaxis"] = {**layout.get("xaxis", {}), "title": L("jf.ar_axel"), "dtick": 1}
    fig.update_layout(**layout)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": "hover"})

# ── What the difference is made of ───────────────────────────────────
with st.container(border=True):
    st.markdown(
        card_header(L("jf.skillnad_rubrik"), f"{a.name} · {b.name} · {selected_year}", ""),
        unsafe_allow_html=True,
    )

    def _relative(x: float, y: float) -> str:
        """`x` against `y`, as Swedish words rather than a signed number."""
        if y == 0:
            return "—"
        change = (x / y - 1) * 100
        value = format_dec(abs(change), 0)
        return L("jf.v0_procent_hogre", v0=value) if change >= 0 else L(
            "jf.v0_procent_lagre", v0=value)

    st.markdown(
        L("jf.skillnad_text",
          v0=a.name,
          v1=_relative(a.price, b.price),
          v2=_relative(a.individual_income, b.individual_income),
          v3=b.name)
    )

vintage_badge()
footer_note()
