"""Responsive breakpoints and accessibility rules, plus the closing `</style>`.

    Last in the composed sheet by necessity: these override the rules above, and
    CSS resolves ties by source order. Moving this earlier silently disables it.

Split out of the 902-line `css.py` by T3.3 (Finding K). The slices are contiguous
and **order-preserving**: CSS resolves equal-specificity conflicts by source
order, so re-ordering these sheets would change the rendering. `css.inject_css()`
concatenates them in the order documented in that module.
"""

from __future__ import annotations

CSS = """/* ==== RESPONSIVE ==== */
@media (max-width: 900px) {
    .shai-stat-strip { grid-template-columns: repeat(2, 1fr); }
    .shai-steps { flex-direction: column; gap: 12px; }
    .shai-step-connector {
        transform: rotate(90deg);
        padding: 4px 0;
        justify-content: center;
    }
}
/* The glossary popover is absolutely positioned at `left: 0` with a 240 px
   floor, so a badge in the right half of a card throws it 480 px out. An
   absolutely positioned box still enlarges its scrolling ancestor even while
   hidden, so on Riksöversikt two closed popovers were what made the page
   drag sideways: 511 px of scroll width on a 390 px screen, with nothing
   visible out of place to explain it.
   Anchored to its right edge instead, it opens leftwards and can never pass
   the screen edge. The floor goes, so it may be as narrow as the room allows. */
@media (max-width: 640px) {
    .shai-help-pop {
        left: auto;
        right: 0;
        min-width: 0;
        width: max-content;
        max-width: calc(100vw - 48px);
    }
}

/* Streamlit keeps its columns side by side at every width. Two top-15 tables
   at 254 px each come to 485 px on a 390 px phone, and because `stMain` has its
   own `overflow-x: auto` the result is not a visible break but a page the
   reader drags left and right. The document never scrolls, so a check on
   the document's own scroll width sees nothing wrong.
   Below 640 px every column takes the full width and they stack. The wide
   thing is then the table alone, which scrolls inside its own box.
   `min-width: 0` is the half that does the work: a flex item defaults to
   `min-width: auto` and refuses to shrink below its content, which is what
   pushed the row wider than the screen in the first place. */
@media (max-width: 640px) {
    [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
    [data-testid="stColumn"] {
        flex: 1 1 100% !important;
        min-width: 100% !important;
    }
}

/* The page header is a title on the left and the analysis year on the right.
   Side by side they need about 520 px; below that the year squeezes the title
   into a ragged two or three lines against the page edge. On a phone the year
   goes under the title instead, left aligned with it, which reads as a
   subtitle rather than as a column that ran out of room. */
@media (max-width: 480px) {
    .shai-page-header {
        flex-direction: column;
        align-items: stretch;
    }
    .shai-header-meta {
        text-align: left;
        margin-top: 10px;
    }
    .shai-year-display { font-size: 28px; line-height: 1.1; }
}
@media (max-width: 520px) {
    .shai-stat-strip { grid-template-columns: 1fr; }
    .shai-stat-cell {
        border-right: none;
        border-bottom: 1px solid #6E8DAF;
    }
    .shai-stat-cell:last-child { border-bottom: none; }
    .shai-hero { padding-left: 1rem; padding-right: 1rem; }
}

/* ==== ACCESSIBILITY ==== */
@media (prefers-reduced-motion: reduce) {
    .shai-step,
    .shai-nav-card,
    .shai-step-arrow-svg,
    .shai-weight-bar {
        transition: none !important;
    }
}
</style>
"""


def inject_css() -> None:
    """Inject global CSS into the current Streamlit page."""
