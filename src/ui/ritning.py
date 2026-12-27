"""The dimension drawing: a house drawn to scale, re-rendered on every input change.

Pure string building. The caller renders it with
``st.markdown(price_drawing(...), unsafe_allow_html=True)``; ``st.html`` strips
``<svg>``. All copy comes in as arguments, so it stays in ``labels.py``.

**Two drawings, one per width.** An SVG scales as a unit, so a drawing laid out
for a desktop renders its 14.5 unit measurements at about 6.6 px on a 390 px
phone. Enlarging the text from a media query does not work either: this module
decides whether a label fits on its dimension line by measuring the string, and
CSS changing the size underneath it would leave those labels overflowing the
plates drawn for them. So the geometry is a parameter, both variants are built
here with their own type size and their own fitting arithmetic, and CSS shows
whichever suits the width. The server cannot know the viewport; this way it
does not need to.

Font sizes are written inline for the same reason. A class could be restyled
without the measurement below hearing about it, and the two would drift.
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape

from src.ui.tokens import COLORS

#: Advance width of one DM Mono glyph as a fraction of the font size. The font
#: is monospaced, so one ratio describes every string. Measured from the
#: original layout, which fitted at 8.6 units for a 14.5 unit font.
_CHAR = 0.593


@dataclass(frozen=True)
class Geometry:
    """Where the drawing puts things, at one particular width.

    All lengths are SVG user units. The viewBox makes them proportional, so a
    variant is defined entirely by these numbers and renders correctly at any
    size the browser gives it.
    """

    name: str
    width: float
    height: float
    bar: float
    left: float
    ground: float
    price_y: float
    down_y: float
    ruler_y: float
    label: float
    tick: float

    def text_width(self, text: str, size: float) -> float:
        return len(text) * _CHAR * size


#: Desktop, the original proportions.
WIDE = Geometry(
    name="wide", width=860, height=490, bar=760, left=24, ground=330,
    price_y=366, down_y=410, ruler_y=456, label=14.5, tick=12,
)

#: Phone. 400 units wide, so at 390 px it draws at almost exactly 1:1 and the
#: 13 unit measurements land at a readable 12.7 px instead of 6.6.
NARROW = Geometry(
    name="narrow", width=400, height=300, bar=300, left=16, ground=165,
    price_y=196, down_y=228, ruler_y=262, label=13, tick=11,
)


def _dim(
    g: Geometry, x1: float, x2: float, y: float, label: str, sub: str, colour: str
) -> str:
    """A dimension line with end ticks.

    The label sits on the line, over a plate the colour of the sheet, when the
    line is long enough to hold it; otherwise it moves to the right of the
    line. Which of the two happens depends on the type size, which is why the
    size travels with the geometry rather than living in a stylesheet.
    """
    ticks = "".join(
        f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y - g.label / 2:.1f}" y2="{y + g.label / 2:.1f}"/>'
        for x in (x1, x2)
    )
    line = (
        f'<g stroke="{colour}" stroke-width="1.4">'
        f'<line x1="{x1:.1f}" x2="{x2:.1f}" y1="{y}" y2="{y}"/>{ticks}</g>'
    )
    text = f"{label} · {sub}"
    need = g.text_width(text, g.label) + 2 * g.label
    style = f'font-size:{g.label}px'
    if x2 - x1 >= need:
        mid = (x1 + x2) / 2
        return (
            f'{line}<rect x="{mid - need / 2:.1f}" y="{y - g.label * 0.85:.1f}" '
            f'width="{need:.1f}" height="{g.label * 1.7:.1f}" fill="{COLORS["bg"]}"/>'
            f'<text class="shai-ritning-m" style="{style}" x="{mid:.1f}" '
            f'y="{y + g.label * 0.36:.1f}" text-anchor="middle" fill="{colour}">{escape(text)}</text>'
        )
    return (
        f'{line}<text class="shai-ritning-m" style="{style}" x="{x2 + g.label * 0.8:.1f}" '
        f'y="{y + g.label * 0.36:.1f}" fill="{colour}">{escape(text)}</text>'
    )


def _one_drawing(
    g: Geometry,
    *,
    price: float,
    down_payment: float,
    scale_max: float,
    price_label: str,
    price_sub: str,
    down_label: str,
    down_sub: str,
    tick_unit: str,
    aria_label: str,
) -> str:
    """The house, its down payment strip, both dimension lines and the ruler."""
    w = max(price / scale_max, 0.02) * g.bar
    h = w * 0.26  # wall height; the roof adds the same again
    wall, roof = g.ground - h, g.ground - 1.9 * h
    x0, x1 = g.left, g.left + w
    down = down_payment / scale_max * g.bar
    ink, soft, mark = COLORS["text_primary"], COLORS["text_secondary"], COLORS["high_risk"]

    def window(at: float) -> str:
        x, y, s = x0 + w * at, wall + h * 0.25, h * 0.34
        return (
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}"/>'
            f'<path d="M{x + s / 2:.1f} {y:.1f}v{s:.1f}M{x:.1f} {y + s / 2:.1f}h{s:.1f}" stroke-width=".8"/>'
        )

    house = (
        f'<g fill="none" stroke="{ink}" stroke-width="2" stroke-linejoin="round">'
        f'<path d="M{x0} {g.ground}V{wall:.1f}L{x0 + w / 2:.1f} {roof:.1f}L{x1:.1f} {wall:.1f}V{g.ground}Z"/>'
        f'<path d="M{x0} {wall:.1f}H{x1:.1f}" stroke-width="1"/>{window(0.12)}{window(0.74)}'
        f'<rect x="{x0 + w * 0.45:.1f}" y="{wall + h * 0.35:.1f}" '
        f'width="{w * 0.1:.1f}" height="{h * 0.65:.1f}"/></g>'
    )
    strip_h = max(h * 0.16, g.label * 0.4)
    strip = (
        f'<rect x="{x0}" y="{g.ground - strip_h:.1f}" width="{max(down, 2):.1f}" '
        f'height="{strip_h:.1f}" fill="{mark}"/>'
    )
    guides = (
        f'<g stroke-dasharray="4 4" stroke-width="1">'
        f'<line x1="{x0 + down:.1f}" x2="{x0 + down:.1f}" y1="{g.ground}" y2="{g.down_y}" stroke="{mark}"/>'
        f'<line x1="{x1:.1f}" x2="{x1:.1f}" y1="{g.ground}" y2="{g.price_y}" stroke="{soft}"/>'
        f'<line x1="{x0}" x2="{x0}" y1="{g.ground}" y2="{g.down_y}" stroke="{soft}"/></g>'
    )

    step = 2_000_000 if scale_max > 6_000_000 else 1_000_000
    ruler = (
        f'<line x1="{g.left}" x2="{g.left + g.bar}" y1="{g.ruler_y}" '
        f'y2="{g.ruler_y}" stroke="{soft}"/>'
    )
    tick_style = f"font-size:{g.tick}px"
    value = 0
    while value <= scale_max:
        x = g.left + value / scale_max * g.bar
        ruler += (
            f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{g.ruler_y - g.tick / 2:.1f}" '
            f'y2="{g.ruler_y + g.tick / 2:.1f}" stroke="{soft}"/>'
            f'<text class="shai-ritning-s" style="{tick_style}" x="{x:.1f}" '
            f'y="{g.ruler_y + g.tick * 1.8:.1f}" text-anchor="middle" fill="{soft}">'
            f"{value // 1_000_000}</text>"
        )
        value += step
    ruler += (
        f'<text class="shai-ritning-s" style="{tick_style}" x="{g.left + g.bar + g.tick:.1f}" '
        f'y="{g.ruler_y + g.tick * 0.4:.1f}" fill="{soft}">{escape(tick_unit)}</text>'
    )

    return (
        f'<svg class="shai-ritning-{g.name}" viewBox="0 0 {g.width:.0f} {g.height:.0f}" '
        f'role="img" aria-label="{escape(aria_label)}">'
        f"{house}{strip}{guides}"
        f"{_dim(g, x0, x1, g.price_y, price_label, price_sub, ink)}"
        f"{_dim(g, x0, x0 + down, g.down_y, down_label, down_sub, mark)}{ruler}</svg>"
    )


def price_drawing(
    *,
    price: float,
    down_payment: float,
    scale_max: float,
    price_label: str,
    price_sub: str,
    down_label: str,
    down_sub: str,
    tick_unit: str,
    aria_label: str,
) -> str:
    """House elevation whose width is the price and whose shaded strip is the down payment.

    ``scale_max`` is the price at the right edge. Keep it fixed for the year (the
    highest price in the panel, rounded up), so two municipalities can be compared.

    Returns both the wide and the narrow drawing. Only one is ever displayed:
    CSS hides the other, which also takes it out of the accessibility tree, so
    a screen reader meets the description once.
    """
    kwargs = dict(
        price=price, down_payment=down_payment, scale_max=scale_max,
        price_label=price_label, price_sub=price_sub,
        down_label=down_label, down_sub=down_sub,
        tick_unit=tick_unit, aria_label=aria_label,
    )
    return (
        '<div class="shai-ritning">'
        f"{_one_drawing(WIDE, **kwargs)}{_one_drawing(NARROW, **kwargs)}</div>"
    )
