"""Design tokens: the palette and the diverging scale.

Split out of `css.py` (902 lines) by T3.3 so the values can be imported without
pulling in three hundred lines of stylesheet, and so a colour change has one
obvious home. `COLORS["accent"]` is also what `.streamlit/config.toml` sets as
`primaryColor`, which drives Streamlit's own widget accents — keep the two in step.

Finding K: files over the project's own limits.
"""

from __future__ import annotations

COLORS = {
    "primary": "#0E2742",
    "primary_light": "#16385C",
    "secondary": "#A9D3F5",
    "accent": "#FFD84D",
    "low_risk": "#8EC5F0",
    "medium_risk": "#E8DDB5",
    "high_risk": "#F39A72",
    "bg": "#16385C",
    "card_bg": "#1B4066",
    "text_primary": "#FFFFFF",
    "text_secondary": "#C9D8E8",
    "text_tertiary": "#B4C7DA",
    "border": "#6E8DAF",
    "grid": "#35577C",
    "hover": "#26507B",
}

DIVERGING_SCALE = [
    "#5FA8E0", "#8EC5F0", "#BFDDF2",
    "#F2EFE4",
    "#F7C9AE", "#F39A72", "#E06A3A",
]


#: One colour per county, for the Län jämförelse trend chart.
#:
#: That chart drew all 21 counties in a single muted colour with Stockholm
#: highlighted, which made every other line anonymous: a reader could see the
#: shape of the spread but could not tell which county was which. These are 21
#: evenly spaced hues at controlled lightness, generated rather than picked so
#: the set is reproducible, then darkened individually until each clears 3:1
#: contrast against the blueprint panel — the point at which a 2px line stays legible.
#:
#: Muted on purpose. The palette has to sit under the navy and gold without
#: competing, and a chart with 21 saturated lines is unreadable however
#: distinct the colours are. Order is stable, so a county keeps its colour
#: between renders and between formula tabs.
COUNTY_PALETTE = (
    "#D28F7E", "#BD9875", "#B69F4D",
    "#A0A63A", "#8BAA50", "#6FB148",
    "#49B53F", "#5BB26D", "#4AB57E",
    "#3EB197", "#5BADB2", "#6EA6C4",
    "#82A0D3", "#979BCE", "#A699D5",
    "#B491D8", "#BD90CB", "#CE87CA",
    "#D585BA", "#CB90A6", "#D18E94",
)
