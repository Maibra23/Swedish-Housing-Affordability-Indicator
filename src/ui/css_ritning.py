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
.shai-ritning-m { font-family: 'DM Mono', monospace; font-size: 14.5px; }
.shai-ritning-s { font-family: 'DM Mono', monospace; font-size: 12px; }
@media (max-width: 760px) {
    [data-testid="stMainBlockContainer"] { margin: 8px; width: calc(100% - 16px); }
    .shai-ritning { overflow-x: auto; }
    .shai-ritning svg { min-width: 560px; }
}
"""
