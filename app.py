"""SHAI — Swedish Housing Affordability Indicator.

Entry point for the Streamlit multi-page dashboard.
Landing page with hero, stat strip, explanation, index visual, steps, nav cards, credibility.
"""

import streamlit as st

from src.ui.labels import L
from src.ui.templates import T

st.set_page_config(
    page_title=L("landing.shai_bostadsekonomisk_hallbarhet"),
    page_icon=None,
    layout="wide",
    initial_sidebar_state="auto",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": L("landing.shai_bostadsekonomisk_hallbarhet_data_scb"),
    },
)

from src.provenance import complete_case_max_year, first_year, n_kommuner
from src.ui.css import inject_css
from src.ui.sidebar import render_sidebar, APP_VERSION
from src.ui.components import card_header, explanation, footer_note, format_pct, vintage_badge
from src.ui.data import load as load_artifact
from src.ui.filters import RISK_LABEL_TO_CODE
from src.ui.landing import (
    render_landing_hero,
    render_landing_stat_strip,
    render_landing_what_is_block,
    render_index_visual_block,
    render_landing_steps,
    render_landing_nav_card,
    render_landing_credibility,
)

#: The stored code back to the word a reader sees. Derived from the one
#: mapping in filters.py rather than retyped, so the two cannot drift.
_CODE_TO_LABEL = {code: label for label, code in RISK_LABEL_TO_CODE.items()}

inject_css()
selections = render_sidebar()

# ── Hero ──────────────────────────────────────────────────────────────
render_landing_hero()

# ── Find a kommun ────────────────────────────────────────────────────
# Directly under the hero, because the commonest reason to open this site is
# one municipality, and before this the shortest route to it was: read the
# landing page, pick a nav card, find the selector, choose. One choice now
# answers the question in place, and the two links carry on from there.
_ranked = load_artifact("affordability_ranked.parquet")
_year = selections["selected_year"]
_year_rows = _ranked[_ranked["year"] == _year]
_names = sorted(_year_rows["region_name"].unique())

with st.container(border=True):
    st.markdown(
        card_header(L("sok.rubrik"), L("sok.hjalp", v0=len(_names)), ""),
        unsafe_allow_html=True,
    )
    _choice = st.selectbox(
        L("sok.valj"), _names, index=None,
        placeholder=L("sok.valj"), key="start_kommun_search",
    )
    if _choice is None:
        st.caption(L("sok.ingen_vald"))
    else:
        _row = _year_rows[_year_rows["region_name"] == _choice].iloc[0]
        st.markdown(
            L("sok.resultat",
              v0=_choice, v1=_year,
              v2=format_pct(float(_row["version_c"])),
              v3=_CODE_TO_LABEL[str(_row["risk_c"])],
              v4=int(_row["rank_c"]), v5=len(_year_rows))
        )
        _c1, _c2 = st.columns(2)
        with _c1:
            st.page_link("pages/03_Kommun_djupanalys.py",
                         label=L("sok.till_kommunanalys"), icon=":material/insights:")
        with _c2:
            st.page_link("pages/07_Jamfor_kommuner.py",
                         label=L("sok.till_jamfor"), icon=":material/compare_arrows:")

# ── Stat strip (connected to hero) ───────────────────────────────────
# Panel dimensions come from the provenance artifact, so the strip cannot keep
# advertising a period the index no longer covers. See Finding H / T1.10.
N_KOMMUNER = n_kommuner()
PERIOD_START, PERIOD_END = first_year(), complete_case_max_year()
N_YEARS = PERIOD_END - PERIOD_START + 1

render_landing_stat_strip([
    {
        "label": "Analysperiod",
        "value": f"{PERIOD_START}–{PERIOD_END}",
        "unit": L("landing.v0_ar_v_v1", v0=N_YEARS, v1=APP_VERSION),
    },
    {"label": "Kommuner", "value": str(N_KOMMUNER), "unit": "analyserade"},
    {"label": L("landing.lan"), "value": "21", "unit": L("landing.jamforda")},
    {"label": "Formler", "value": "3", "unit": "indexversioner"},
])

explanation(L("landing.forklaring_statistik", v0=N_KOMMUNER, v1=N_YEARS, v2=PERIOD_END))
vintage_badge()

# ── What is SHAI? ────────────────────────────────────────────────────
render_landing_what_is_block()

# ── Index overview (weights + flow SVG) ──────────────────────────────
render_index_visual_block()

# ── Pipeline steps ───────────────────────────────────────────────────
render_landing_steps()

# ── Navigation cards ─────────────────────────────────────────────────
st.markdown(T("landing.vad_hittar_du_har"), unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(render_landing_nav_card(
        L("landing.riksoversikt"),
        L("landing.nationell_overblick_med_karta_histogram_och", v0=N_KOMMUNER),
        tag="SIDA 01",
    ), unsafe_allow_html=True)
    st.markdown(render_landing_nav_card(
        L("landing.lan_jamforelse"),
        L("landing.21_lan_jamforda_under_tre_ekonometriska"),
        tag="SIDA 02",
    ), unsafe_allow_html=True)
with col2:
    st.markdown(render_landing_nav_card(
        "Kommunanalys",
        L("landing.kommun_djupanalys_beskrivning"),
        tag="SIDA 03",
    ), unsafe_allow_html=True)
    st.markdown(render_landing_nav_card(
        "Kontantinsats",
        L("landing.jamfor_insatskrav_under_fem_regulatoriska"),
        tag="SIDA 04",
    ), unsafe_allow_html=True)
with col3:
    st.markdown(render_landing_nav_card(
        "Scenariosimulator",
        L("landing.stresstesta_med_ranta_inkomst_och"),
        tag="SIDA 05",
    ), unsafe_allow_html=True)
    st.markdown(render_landing_nav_card(
        "Metodologi",
        L("landing.formler_datakallor_begransningar_f1f10_och"),
        tag="SIDA 06",
    ), unsafe_allow_html=True)

# ── Credibility block ────────────────────────────────────────────────
render_landing_credibility(version=APP_VERSION)

# ── Footer ───────────────────────────────────────────────────────────
footer_note()
