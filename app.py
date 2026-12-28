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
from src.jamfor.compare import build_side
from src.ui.components import (
    card_header,
    explanation,
    footer_note,
    format_dec,
    format_pct,
    format_sek,
    vintage_badge,
)
from src.ui.sweden_map import sweden_svg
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

# ── Find a kommun, on the map ────────────────────────────────────────
# The commonest reason to open this site is one municipality, and the shortest
# route to one used to be: read the landing page, pick a nav card, find the
# selector, choose. The map says what the site is about before a word is read,
# and the selector answers in place beside it.
_ranked = load_artifact("affordability_ranked.parquet")
_year = selections["selected_year"]
_year_rows = _ranked[_ranked["year"] == _year]
_names = sorted(_year_rows["region_name"].unique())
_counts = _year_rows["risk_c"].value_counts()
_legend = " · ".join((
    L("sok.legend_lag", v0=int(_counts.get("lag", 0))),
    L("sok.legend_medel", v0=int(_counts.get("medel", 0))),
    L("sok.legend_hog", v0=int(_counts.get("hog", 0))),
))

with st.container(border=True):
    st.markdown(
        card_header(L("sok.rubrik"), L("sok.hjalp", v0=len(_names)), ""),
        unsafe_allow_html=True,
    )
    _col_map, _col_text = st.columns([1, 2], gap="large")

    with _col_text:
        _choice = st.selectbox(
            L("sok.valj"), _names, index=None,
            placeholder=L("sok.valj"), key="start_kommun_search",
        )
        if _choice is None:
            _row = None
            st.markdown(L("sok.snitt_mening",
                          v0=format_pct(float(_year_rows["version_c"].mean())),
                          v1=len(_names)))
            # The same three cards as the chosen state, carrying the national
            # figures. Without them the column ended half way up the map and
            # the first thing most visitors see was the emptier layout.
            _lo, _hi = _year_rows["version_c"].min(), _year_rows["version_c"].max()
            _cells = (
                (L("sok.snitt"), format_pct(float(_year_rows["version_c"].mean()))),
                (L("sok.spann"), L("sok.spann_varde",
                                   v0=format_pct(float(_lo)), v1=format_pct(float(_hi)))),
                (L("sok.antal_kommuner"), str(len(_names))),
            )
            for _col, (_label, _value) in zip(st.columns(3), _cells):
                with _col:
                    st.markdown(
                        f'<div class="shai-card"><div class="shai-kpi-label">{_label}</div>'
                        f'<div class="shai-kpi-value" style="font-size:19px">{_value}</div></div>',
                        unsafe_allow_html=True,
                    )
        else:
            _row = _year_rows[_year_rows["region_name"] == _choice].iloc[0]
            # Through the same builder Sida 07 uses, so the saving time here
            # and the saving time there cannot disagree.
            _side = build_side(_ranked, _choice, _year)
            st.markdown(L("sok.mening",
                          v0=format_pct(float(_row["version_c"])),
                          v1=_choice,
                          v2=format_dec(_side.years_to_save)))
            _a, _b, _c = st.columns(3)
            for _col, _label, _value in (
                (_a, L("sok.medelpris"), f"{format_sek(_row['transaction_price_sek'])} SEK"),
                (_b, L("sok.rang"), f"{int(_row['rank_c'])} / {len(_year_rows)}"),
                (_c, L("sok.riskklass"), _CODE_TO_LABEL[str(_row["risk_c"])]),
            ):
                with _col:
                    st.markdown(
                        f'<div class="shai-card"><div class="shai-kpi-label">{_label}</div>'
                        f'<div class="shai-kpi-value" style="font-size:19px">{_value}</div></div>',
                        unsafe_allow_html=True,
                    )
        st.caption(_legend)
        _l1, _l2 = st.columns(2)
        with _l1:
            st.page_link("pages/03_Kommun_djupanalys.py",
                         label=L("sok.till_kommunanalys"), icon=":material/insights:")
        with _l2:
            st.page_link("pages/07_Jamfor_kommuner.py",
                         label=L("sok.till_jamfor"), icon=":material/compare_arrows:")

    with _col_map:
        _alt = (
            L("sok.kartbild_vald", v0=len(_names), v1=_legend, v2=_choice)
            if _choice is not None
            else L("sok.kartbild", v0=len(_names), v1=_legend)
        )
        st.markdown(
            sweden_svg(
                _year_rows,
                selected_code=None if _row is None else str(_row["region_code"]),
                label=_alt,
            ),
            unsafe_allow_html=True,
        )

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
