"""KPI card CSS: the card, its compact variant, and the metric widget beside it.

Split from `css_components.py` when that file reached the project's 400-line
limit (Finding K, the same rule T3.3 applied to `css.py`). This is the one
component with three variants, four colour variants and a Streamlit widget
to override, so it is the slice that earns its own file.

Composed immediately after `css_components.py`, which is where these rules
used to sit. Order matters between rules of equal specificity, and nothing
here shares a selector with the card, pill, table or footer rules around it,
so the move is safe; keep it in that position all the same.
"""

from __future__ import annotations

CSS = """/* ---- KPI card ---- */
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
"""
