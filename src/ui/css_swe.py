"""CSS for the inline Sweden map on the start page.

Its own sheet rather than a few rules in `css_components.py`, which is already
at the project's size limit, and because the map is one component with an
animation, a hover state and a breakpoint of its own.
"""

from __future__ import annotations

CSS = """
.shai-swe { width: 100%; }
/* Sized by height, not width. Sweden is twice as tall as it is wide, so a
   width that looks modest still makes a 650px column, and with nothing
   selected the text beside it ends less than half way down. */
.shai-swe svg { width: auto; max-height: 400px; height: auto; display: block; margin: 0 auto; }
.shai-swe path {
    stroke: #16385C;
    stroke-width: 0.5;
    vector-effect: non-scaling-stroke;
    transition: fill-opacity 160ms ease;
}
/* The sheet inks itself in from north to south on load. Each path carries its
   own delay, written by the map module, so the order is geographic rather than
   whatever order the file happened to store. */
/* The entrance animates `opacity`, not `fill-opacity`, and the two are kept
   apart on purpose. An animation with `both` holds its last keyframe, and a
   held keyframe outranks an ordinary declaration: when the entrance ended on
   `fill-opacity: 1` it silently beat both the dim below and the hover state,
   so selecting a municipality changed nothing on the map. Different property,
   no contest. */
.shai-swe path { animation: shai-ink 420ms ease both; }
@keyframes shai-ink {
    from { opacity: 0; }
    to   { opacity: 1; }
}
/* Hover names a municipality through the SVG title element, which needs no
   script and reaches assistive technology. */
.shai-swe path:hover { fill-opacity: 1; stroke: #FFFFFF; stroke-width: 1.2; }
/* The ring marking the chosen municipality. It pulses once on arrival so
   the eye is taken to it, then stops: a ring that keeps pulsing competes
   with the reading underneath it. */
.shai-swe-pin { animation: shai-pin 700ms ease-out 1 both; transform-origin: center; }
@keyframes shai-pin {
    from { r: 34; opacity: 0; }
    to   { r: 16; opacity: 1; }
}

/* Below the breakpoint the columns stack, and the control goes first. The
   map leads on a desktop, where it sits beside the answer and costs nothing
   to look at; stacked on a phone it would be 300px of scrolling before the
   reader reaches the thing they came to use. The order is scoped to the row
   that actually holds a map, so every other two-column layout on the site
   keeps the order it was written in. */
@media (max-width: 640px) {
    .shai-swe svg { max-height: 260px; }
    /* The child combinator is load-bearing. Without it the rule also matched
       the first of the three cards nested inside the text column, which is a
       descendant of the same row, and sent that card to the bottom. */
    [data-testid="stHorizontalBlock"]:has(.shai-swe) > [data-testid="stColumn"]:first-child {
        order: 2;
    }
}

/* An entrance animation is decoration. Readers who have asked for less motion
   get the finished sheet immediately, and the hover transition goes too. */
@media (prefers-reduced-motion: reduce) {
    .shai-swe path,
    .shai-swe-pin {
        animation: none;
        transition: none;
    }
}
"""
