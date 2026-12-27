"""CSS for the blueprint sheet: grid, frame and the dimension drawing.

Add ``CSS`` to the cascade in ``css.py`` after ``_LAYOUT``. Every class needs a row in
``docs/DESIGN_SYSTEM.md`` (``test_design_system_doc.py`` checks both directions).
"""

from __future__ import annotations

CSS = """
.stApp {
    background-color: #16385C;
    background-image:
        linear-gradient(rgba(255,255,255,.07) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,.07) 1px, transparent 1px),
        linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px);
    background-size: 120px 120px, 120px 120px, 24px 24px, 24px 24px;
}
[data-testid="stMain"] { background: transparent; }
[data-testid="stMainBlockContainer"] { border: 2px solid rgba(255,255,255,.85); margin: 20px; width: calc(100% - 40px); }
.shai-ritning svg { width: 100%; max-width: 860px; height: auto; display: block; }
/* Family only. The size is written inline by the drawing, which also measures
   the strings to decide whether a label fits on its dimension line; setting it
   here as well would let the two drift apart silently. */
.shai-ritning-m { font-family: 'DM Mono', monospace; }
.shai-ritning-s { font-family: 'DM Mono', monospace; }
/* One drawing per width. The narrow variant is laid out for 400 units, so at
   390 px it renders near 1:1 and its measurements stay readable, where the
   wide one would shrink them to about 6.6 px. Hiding the other also takes it
   out of the accessibility tree, so the description is announced once. */
/* Qualified by the parent on purpose: `.shai-ritning svg` above is a class
   plus an element and would otherwise out-rank a bare class here, and both
   drawings would show at once. */
.shai-ritning svg.shai-ritning-narrow { display: none; }
@media (max-width: 760px) {
    [data-testid="stMainBlockContainer"] { margin: 8px; width: calc(100% - 16px); }
    .shai-ritning svg.shai-ritning-wide { display: none; }
    .shai-ritning svg.shai-ritning-narrow { display: block; }
}
"""
