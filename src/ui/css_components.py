"""Component CSS: page header, KPI card, generic card, risk pill, table, footer.

    One block per component the data pages compose.

Split out of the 902-line `css.py` by T3.3 (Finding K). The slices are contiguous
and **order-preserving**: CSS resolves equal-specificity conflicts by source
order, so re-ordering these sheets would change the rendering. `css.inject_css()`
concatenates them in the order documented in that module.
"""

from __future__ import annotations

CSS = """/* ---- Page header (full row) ---- */
.shai-page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    border-bottom: 1.5px solid #6E8DAF;
    padding-bottom: 20px;
    margin-bottom: 24px;
}
.shai-header-meta {
    text-align: right;
    flex-shrink: 0;
}
.shai-year-display {
    font-family: 'Work Sans', sans-serif;
    font-size: 36px;
    font-weight: 300;
    color: #B4C7DA;
    line-height: 1;
}
.shai-year-label {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #B4C7DA;
    margin-top: 4px;
}

/* ---- Page title block ---- */
.shai-eyebrow {
    font-family: 'Work Sans', sans-serif;
    font-weight: 600;
    font-size: var(--shai-label-upper);
    text-transform: uppercase;
    letter-spacing: var(--shai-label-track);
    color: #FFD84D;
    margin-bottom: 4px;
}
.shai-page-title {
    font-family: 'Work Sans', sans-serif;
    font-weight: 700;
    font-size: 28px;
    color: #FFFFFF;
    margin: 0 0 4px 0;
    line-height: 1.2;
}
.shai-page-subtitle {
    font-family: 'Work Sans', sans-serif;
    font-weight: 400;
    font-size: 14px;
    color: #C9D8E8;
    margin-bottom: 0;
}

/* ---- KPI card ---- */
.shai-kpi-card {
    background: #1B4066;
    border: 1px solid #6E8DAF;
    border-radius: 4px;
    padding: 22px 24px;
    position: relative;
    overflow: hidden;
}
.shai-kpi-card::before {
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
}
.shai-kpi-card.variant-default::before { background: #0E2742; }
.shai-kpi-card.variant-accent::before  { background: #FFD84D; }
.shai-kpi-card.variant-danger::before  { background: #F39A72; }
.shai-kpi-card.variant-success::before { background: #8EC5F0; }

.shai-kpi-label {
    font-family: 'Work Sans', sans-serif;
    font-weight: 600;
    font-size: 10.5px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #C9D8E8;
    margin-bottom: 8px;
}
.shai-kpi-value {
    font-family: 'Work Sans', sans-serif;
    font-weight: 700;
    /* Fluid rather than a fixed 32px: four KPI cards in a row at tablet width
       left too little room for the value, so the unit broke mid-word and
       "47 252 SEK" rendered as "47 252 S" above a stray "EK". */
    font-size: clamp(18px, 2.3vw, 32px);
    color: #FFFFFF;
    font-variant-numeric: tabular-nums;
    line-height: 1.15;
}
.shai-kpi-unit {
    font-size: 14px;
    font-weight: 400;
    color: #C9D8E8;
    margin-left: 4px;
}
.shai-kpi-delta {
    font-family: 'DM Mono', monospace;
    font-size: 12px;
    margin-top: 6px;
    font-variant-numeric: tabular-nums;
}
/* Literal hex, like the rest of this sheet: `CSS` is a plain string because CSS
   braces make an f-string impossible, so tokens cannot be interpolated here.
   Keep these in step with the tokens module by hand.
   Direction picks the arrow; sentiment picks the colour. They are separate
   because whether "up" is good depends on the metric, not on the arithmetic.
   Colouring by direction alone showed a falling affordability index in green. */
.shai-kpi-delta.shai-mood-good    { color: #8EC5F0; }
.shai-kpi-delta.shai-mood-bad     { color: #F39A72; }
.shai-kpi-delta.shai-mood-neutral { color: #C9D8E8; }
.shai-kpi-card--tipped { cursor: help; }

/* ---- Compact KPI card: five across, not four ----
   The regime row on Sida 04 puts five cards where every other page puts four,
   in a column about 140px wide, which wrapped the labels mid-word and broke
   amounts between their digits. The text-fit guards miss that, because wrapped
   text is not clipped text. The Streamlit metric widget these cards replaced
   carried its own smaller clamp, below; this is the same for our own card.
   keep-all is the load-bearing half: amounts are written with non-breaking
   spaces, so each is one token that stays on one line unless a rule allows a
   break inside it. */
.shai-kpi-card--compact { padding: 14px 15px; }
.shai-kpi-card--compact .shai-kpi-label { font-size: 9.5px; letter-spacing: 0.5px; margin-bottom: 6px; }
.shai-kpi-card--compact .shai-kpi-value { font-size: clamp(15px, 1.5vw, 23px); overflow-wrap: normal; word-break: keep-all; }
.shai-kpi-card--compact .shai-kpi-unit { font-size: 11px; }
.shai-kpi-card--compact .shai-kpi-delta { font-size: 11px; }

/* ---- Streamlit metric widget: wrap long values rather than clipping them ----
   Streamlit sets white-space:nowrap and text-overflow:ellipsis on a <p> nested
   inside stMetricValue, not on the container, so a rule aimed at the container
   alone loses the cascade. On the five-across regime cards (sida 04) that hid
   part of the largest kontantinsats below roughly 1400px, showing "2 041 3" and
   an ellipsis instead of the number. A value that wraps is always better than a
   value the reader cannot see.
   Selectors here are attribute-based rather than class-based, so the shai-
   prefix rule these sheets are checked against does not apply to them. */
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] *,
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] *,
[data-testid="stMetricDelta"],
[data-testid="stMetricDelta"] * {
    white-space: normal !important;
    overflow-wrap: anywhere;
    text-overflow: clip !important;
}
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] * {
    font-size: clamp(15px, 1.8vw, 24px) !important;
    line-height: 1.2 !important;
}

/* ---- Generic card ---- */
.shai-card {
    background: #1B4066;
    border: 1px solid #6E8DAF;
    border-radius: 4px;
    padding: 22px 24px;
    margin-bottom: 16px;
}
.shai-card-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    border-bottom: 1px solid #6E8DAF;
    padding-bottom: 14px;
    margin-bottom: 16px;
}
.shai-card-title {
    font-family: 'Work Sans', sans-serif;
    font-weight: 700;
    font-size: 15px;
    color: #FFFFFF;
}
.shai-card-subtitle {
    font-family: 'Work Sans', sans-serif;
    font-weight: 400;
    font-size: 12px;
    color: #C9D8E8;
    margin-top: 2px;
}
.shai-card-tag {
    font-family: 'DM Mono', monospace;
    font-size: 9.5px;
    text-transform: uppercase;
    color: #B4C7DA;
    letter-spacing: 0.5px;
}

/* ---- Streamlit container as card ---- */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #1B4066;
    border: 1px solid #6E8DAF !important;
    border-radius: 4px;
}

/* ---- Risk pill ---- */
.shai-risk-pill {
    display: inline-block;
    font-family: 'Work Sans', sans-serif;
    font-weight: 600;
    font-size: 10.5px;
    text-transform: uppercase;
    letter-spacing: 0.7px;
    padding: 3px 10px;
    border-radius: 3px;
}
.shai-risk-pill.lag {
    background: rgba(46, 125, 91, 0.12);
    border: 1px solid rgba(46, 125, 91, 0.30);
    color: #8EC5F0;
}
.shai-risk-pill.medel {
    background: rgba(212, 160, 60, 0.12);
    border: 1px solid rgba(212, 160, 60, 0.30);
    color: #E8DDB5;
}
.shai-risk-pill.hog {
    background: rgba(185, 74, 72, 0.12);
    border: 1px solid rgba(185, 74, 72, 0.30);
    color: #F39A72;
}

/* ---- Table styling ---- */
.shai-table {
    width: 100%;
    border-collapse: collapse;
    font-family: 'Work Sans', sans-serif;
    font-size: 13px;
}
.shai-table thead th {
    font-weight: 600;
    font-size: 10.5px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #C9D8E8;
    border-bottom: 1.5px solid #FFFFFF;
    padding: 8px 12px;
    text-align: left;
}
.shai-table thead th.shai-num {
    text-align: right;
}
.shai-table tbody td {
    padding: 8px 12px;
    border-bottom: 1px solid #6E8DAF;
    color: #FFFFFF;
}
.shai-table tbody td.shai-num {
    text-align: right;
    font-family: 'DM Mono', monospace;
    font-size: 12px;
    font-variant-numeric: tabular-nums;
}
.shai-table tbody td.shai-kommun-name {
    font-weight: 600;
    color: #FFFFFF;
}
.shai-table tbody td.shai-rank-cell {
    width: 40px;
    text-align: center;
}
.shai-table tbody tr:hover {
    background: #26507B;
}

/* ---- Footer note ---- */
.shai-footer-note {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 16px;
    font-size: 11px;
    color: #B4C7DA;
    padding: 12px 0;
    border-top: 1px solid #6E8DAF;
    margin-top: 32px;
}
.shai-footer-note code {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    background: #1B4066;
    border: 1px solid #6E8DAF;
    padding: 2px 6px;
    border-radius: 3px;
}

/* ---- Explanation line (T3.4) ---- */
/* Prose under a bare number. Muted and smaller than body text: it explains the
   figure above, it does not compete with it. */
.shai-explanation {
    font-size: 12.5px;
    line-height: 1.55;
    color: #C9D8E8;
    margin: 6px 0 2px 0;
    max-width: 78ch;
}

/* ---- Glossary badge (T3.5) ---- */
/* CSS-only popover: opens on hover AND on keyboard focus, so it is reachable
   without a pointer. `title=` attributes, which this replaces, are neither
   focusable nor visible on touch. */
.shai-help { position: relative; display: inline-block; margin-left: 6px; }

.shai-help-mark {
    width: 16px;
    height: 16px;
    border-radius: 50%;
    border: 1px solid #FFD84D;
    background: transparent;
    color: #FFD84D;
    font-size: 11px;
    line-height: 1;
    cursor: help;
    padding: 0;
}

.shai-help-mark:focus-visible { outline: 2px solid #FFD84D; outline-offset: 2px; }

.shai-help-pop {
    position: absolute;
    top: 22px;
    left: 0;
    z-index: 40;
    min-width: 240px;
    max-width: 340px;
    padding: 10px 12px;
    background: #1B4066;
    border: 1px solid #6E8DAF;
    border-radius: 6px;
    box-shadow: 0 6px 18px rgba(11, 31, 63, 0.12);
    font-size: 12px;
    line-height: 1.5;
    color: #FFFFFF;
    opacity: 0;
    visibility: hidden;
    transition: opacity 120ms ease;
}

.shai-help:hover .shai-help-pop,
.shai-help-mark:focus + .shai-help-pop,
.shai-help-mark:focus-visible + .shai-help-pop { opacity: 1; visibility: visible; }

.shai-help-pop dl { margin: 0; }
.shai-help-pop dt { font-weight: 600; margin-top: 6px; }
.shai-help-pop dt:first-child { margin-top: 0; }
.shai-help-pop dd { margin: 2px 0 0 0; color: #C9D8E8; }

/* ---- Data vintage badge (T3.6) ---- */
/* Finding C: the app used to claim freshness from the clock. This states the
   artifact's build date, where a reader will actually see it. */
.shai-vintage {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 3px 10px;
    border: 1px solid #6E8DAF;
    border-radius: 999px;
    background: #1B4066;
    font-size: 11.5px;
    color: #C9D8E8;
    letter-spacing: 0.01em;
}

.shai-vintage-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #8EC5F0;
}

/* County chips in the Sida 02 selector: BaseWeb caps tag width and cuts the
   longest name ("Västra Götalands län") with an ellipsis. Let tags fit the name. */
[data-testid="stMultiSelect"] [data-baseweb="tag"] {
    max-width: none;
}
[data-testid="stMultiSelect"] [data-baseweb="tag"] span {
    max-width: none;
    overflow: visible;
    text-overflow: clip;
}
"""
