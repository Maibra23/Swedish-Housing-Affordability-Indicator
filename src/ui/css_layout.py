"""Shell CSS: custom properties, Streamlit chrome and the sidebar.

    Carries the opening `<style>` tag, so it stays first in the composed sheet.
    There is no `@import` any more: Work Sans and DM Mono are declared as
    `[[theme.fontFaces]]` in `.streamlit/config.toml` and served from
    `static/fonts`, so the app asks Google for nothing at runtime and renders
    the same offline.

Split out of the 902-line `css.py` by T3.3 (Finding K). The slices are contiguous
and **order-preserving**: CSS resolves equal-specificity conflicts by source
order, so re-ordering these sheets would change the rendering. `css.inject_css()`
concatenates them in the order documented in that module.
"""

from __future__ import annotations

CSS = """
<style>

/* ---- CSS custom properties ---- */
:root {
    --shai-pad-x: 1.5rem;
    --shai-pad-y: 2rem;
    --shai-label-upper: 11px;
    --shai-label-track: 1.5px;
    --shai-brand-bar-offset: 14px;
    --shai-hero-pad-top: 0.35rem;
}

/* ---- Root overrides ---- */
html, body, [class*="css"] {
    font-family: 'Work Sans', sans-serif;
    color: #FFFFFF;
}
.main .block-container {
    padding: 32px 40px;
    max-width: 1480px;
}

/* ---- Hide Streamlit chrome ---- */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header[data-testid="stHeader"] {
    visibility: hidden;
    height: 0;
    padding: 0;
    margin: 0;
    min-height: 0;
}

/* ════ SIDEBAR — always visible, responsive ════════════════════════════ */

/* Desktop (≥ 769px): sidebar permanently open, all toggle buttons hidden */
@media (min-width: 769px) {
    /* Exterior button: the ">" that reopens a collapsed sidebar */
    [data-testid="collapsedControl"],
    [data-testid="stExpandSidebarButton"] {
        display: none !important;
    }
    /* Interior buttons: the close/collapse arrow inside the sidebar */
    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"],
    section[data-testid="stSidebar"] button[aria-label="Close sidebar"],
    section[data-testid="stSidebar"] button[aria-label="Collapse sidebar"] {
        display: none !important;
    }
    /* Keep sidebar on-screen even if Streamlit applies a hide transform */
    section[data-testid="stSidebar"] {
        transform: translateX(0) !important;
        min-width: 260px !important;
        width: 260px !important;
    }
}

/* Mobile / tablet (≤ 768px): natural Streamlit overlay toggle */
@media (max-width: 768px) {
    /* The reopen button. Streamlit 1.55 renders it as stExpandSidebarButton
       inside the header, which the chrome rules above hide; collapsedControl
       is its old id. Without this rule a phone had no way to open the sidebar,
       which holds the navigation and the year selector. */
    [data-testid="collapsedControl"],
    [data-testid="stExpandSidebarButton"] {
        display: flex !important;
        visibility: visible !important;
        position: fixed;
        top: 10px;
        left: 10px;
        z-index: 1000;
        background: #0E2742;
        color: #FFFFFF;
        border-radius: 6px;
        padding: 4px;
        box-shadow: 0 1px 4px rgba(11, 31, 63, 0.25);
    }
    [data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"] {
        color: #FFFFFF !important;
    }
    section[data-testid="stSidebar"] {
        width: min(280px, 85vw) !important;
        min-width: unset !important;
    }
    .main .block-container {
        padding: 16px !important;
    }
}

/* ---- App background ---- */
.stApp { background-color: #1B4066; }

/* ---- Main content text color ---- */
[data-testid="stMain"],
[data-testid="stMain"] .block-container {
    color: #FFFFFF;
}
[data-testid="stMain"],
[data-testid="stSidebar"] {
    padding-top: 0;
    margin-top: 0;
}

/* ---- Sidebar dark navy ---- */
section[data-testid="stSidebar"] {
    background-color: #0E2742;
    color: #FFFFFF;
    min-width: 260px !important;
    width: 260px !important;
    border-right: 1px solid #6E8DAF;
}
section[data-testid="stSidebar"] > div {
    width: 260px !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding: var(--shai-pad-x) var(--shai-pad-y);
}
section[data-testid="stSidebar"] .block-container {
    padding-left: 0;
    padding-right: 0;
}
section[data-testid="stSidebar"] .stMarkdown,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] p {
    color: #FFFFFF !important;
}
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stRadio label {
    color: #B4C7DA !important;
}

/* Navigation labels. Streamlit clips a page link with an ellipsis rather than
   wrapping it, and the sidebar is a fixed 260px, so the longest label has a
   fixed budget: at 16px Work Sans "Metodologi och källor" needed 169px of a
   160px box and arrived as "Metodologi och källc". 14.5px fits every label
   with room to spare, and the browser test now measures them, so the next long
   page name fails there rather than in the sidebar.
   The label is a paragraph inside a markdown container inside the link's span,
   and that container sets its own size, so a rule on the span alone is
   overridden by the time it reaches the text. */
section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] span,
section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] p {
    font-size: 14.5px !important;
}

/* ---- Sidebar brand (KRI-style) ---- */
.shai-sidebar-brand {
    border-bottom: 1px solid rgba(255,255,255,0.1);
    padding-bottom: 16px;
    margin-bottom: 16px;
}
.shai-brand-mark {
    font-family: 'Work Sans', sans-serif;
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: #FFD84D;
    font-weight: 600;
    padding-left: var(--shai-brand-bar-offset);
    position: relative;
}
.shai-brand-mark::before {
    content: '';
    position: absolute;
    left: 0;
    top: 0;
    width: 4px;
    height: 16px;
    background: #FFD84D;
    border-radius: 1px;
}
.shai-brand-title {
    font-family: 'Work Sans', sans-serif;
    font-size: 17px;
    font-weight: 700;
    color: #FFFFFF;
    margin: 6px 0 2px 0;
    line-height: 1.3;
}
.shai-brand-sub {
    font-family: 'Work Sans', sans-serif;
    font-size: 12px;
    color: #B4C7DA;
}
.shai-sidebar-section-label {
    font-family: 'Work Sans', sans-serif;
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: #B4C7DA;
    font-weight: 600;
    margin-bottom: 8px;
}

/* ---- Sidebar page links ---- */
section[data-testid="stSidebarContent"] a[href] {
    display: block;
    padding: 8px 12px;
    color: rgba(255,255,255,0.65) !important;
    text-decoration: none !important;
    font-size: 13px;
    border-radius: 4px;
    margin-bottom: 2px;
    transition: background 0.15s, color 0.15s;
    border-left: 3px solid transparent;
}
section[data-testid="stSidebarContent"] a[href]:hover {
    background: rgba(255,255,255,0.08);
    color: #FFFFFF !important;
}
section[data-testid="stSidebarContent"] a[href][aria-current="page"] {
    background: rgba(255, 216, 77, 0.12);
    color: #FFFFFF !important;
    border-left-color: #FFD84D;
}

/* ---- Control label (sidebar) ---- */
.shai-control-label {
    font-family: 'Work Sans', sans-serif;
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: var(--shai-label-track);
    color: #B4C7DA;
    font-weight: 600;
    margin-bottom: 6px;
}
/* Streamlit wraps label copy in <span>; sidebar span { white } was overriding these */
section[data-testid="stSidebar"] .shai-control-label,
section[data-testid="stSidebar"] .shai-control-label span {
    color: #FFD84D !important;
}
section[data-testid="stSidebar"] .shai-risk-legend-row span:not(.shai-risk-legend-dot) {
    color: rgba(255, 255, 255, 0.92) !important;
}

/* ---- Sidebar pills/chips ---- */
/* Inline code. Streamlit's dark theme paints `code` a green that belongs to no
   token here, and it reached the page wherever Markdown used backticks: the
   footer version badge, the methodology formulas, the variable names in the
   source tables. One rule, so a green never means anything by accident. */
[data-testid="stMain"] code, [data-testid="stSidebar"] code {
    color: #C9D8E8;
}

/* st.pills markup differs by Streamlit version, and Streamlit Cloud installs the
   newest release the requirement allows, so every rule names both shapes:
     1.55:  <button kind="pills|pillsActive">, selection only in `kind`
     1.66+: <button data-variant="pills" data-selected="true">, React Aria
            state in data-hovered / data-pressed / data-focus-visible
   Matching only the 1.55 shape left 1.66 on Streamlit's defaults: white pills
   (the sidebar's secondary background) under the white sidebar text rule, so
   the years were invisible. Descendant span/p are listed because the sidebar
   forces those white with !important. */
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button,
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button :is(span, p) {
    font-family: 'DM Mono', monospace !important;
    font-size: 11px !important;
    color: rgba(255,255,255,0.85) !important;
}
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button {
    background: rgba(255,255,255,0.10) !important;
    border: 1px solid rgba(255,255,255,0.25) !important;
    border-radius: 4px !important;
    padding: 5px 10px !important;
    transition: background 0.15s !important;
}
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button:is(:hover, [data-hovered="true"], :focus-visible, [data-focus-visible="true"]) {
    background: rgba(255,255,255,0.18) !important;
}
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button:is(:hover, [data-hovered="true"], :focus-visible, [data-focus-visible="true"]),
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button:is(:hover, [data-hovered="true"], :focus-visible, [data-focus-visible="true"]) :is(span, p) {
    color: #FFFFFF !important;
}
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button:is(:active, [data-pressed="true"]) {
    background: rgba(255, 216, 77, 0.35) !important;
    border-color: #FFD84D !important;
}
/* Selected, in every interaction state: solid gold with navy text. */
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button:is([kind="pillsActive"], [data-selected="true"]),
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button:is([kind="pillsActive"], [data-selected="true"]):is(:hover, [data-hovered="true"], :focus, :focus-visible, :active, [data-pressed="true"]) {
    background: #FFD84D !important;
    border-color: #FFD84D !important;
}
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button:is([kind="pillsActive"], [data-selected="true"]),
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button:is([kind="pillsActive"], [data-selected="true"]) :is(span, p) {
    color: #0E2742 !important;
    font-weight: 500 !important;
}
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] [role="radiogroup"],
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] [role="tablist"] {
    background: transparent !important;
    border: none !important;
    gap: 4px !important;
}

/* ---- Risk legend (sidebar) ---- */
.shai-risk-legend {
    margin: 8px 0 10px 0;
}
.shai-risk-legend-row {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 12px;
    color: rgba(255,255,255,0.92);
    margin-bottom: 4px;
}
.shai-risk-legend-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
}

/* ---- Sidebar footer ---- */
.shai-sidebar-footer {
    font-size: 10px;
    color: #C9D8E8;
    margin-top: 32px;
    padding-top: 12px;
    border-top: 1px solid rgba(255,255,255,0.1);
}

"""
