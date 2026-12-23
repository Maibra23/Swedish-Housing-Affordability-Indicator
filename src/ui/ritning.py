"""The dimension drawing: a house drawn to scale, re-rendered on every input change.

Pure string building. The caller renders it with
``st.markdown(price_drawing(...), unsafe_allow_html=True)``; ``st.html`` strips
``<svg>``. All copy comes in as arguments, so it stays in ``labels.py``.
"""

from __future__ import annotations

from html import escape

from src.ui.tokens import COLORS

_W = 760  # drawing width that equals ``scale_max``
_LEFT = 24
_GROUND = 330


def _dim(x1: float, x2: float, y: float, label: str, sub: str, colour: str) -> str:
    """A dimension line with end ticks. The label moves right of the line when it does not fit on it."""
    ticks = "".join(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y - 7}" y2="{y + 7}"/>' for x in (x1, x2))
    line = f'<g stroke="{colour}" stroke-width="1.4"><line x1="{x1:.1f}" x2="{x2:.1f}" y1="{y}" y2="{y}"/>{ticks}</g>'
    text = f"{label} · {sub}"
    need = len(text) * 8.6 + 28
    if x2 - x1 >= need:
        mid = (x1 + x2) / 2
        return (
            f'{line}<rect x="{mid - need / 2:.1f}" y="{y - 12}" width="{need:.1f}" height="24" fill="{COLORS["bg"]}"/>'
            f'<text class="shai-ritning-m" x="{mid:.1f}" y="{y + 5}" text-anchor="middle" fill="{colour}">{escape(text)}</text>'
        )
    return f'{line}<text class="shai-ritning-m" x="{x2 + 12:.1f}" y="{y + 5}" fill="{colour}">{escape(text)}</text>'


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
    """
    w = max(price / scale_max, 0.02) * _W
    h = w * 0.26  # wall height; the roof adds the same again
    wall, roof = _GROUND - h, _GROUND - 1.9 * h
    x0, x1 = _LEFT, _LEFT + w
    down = down_payment / scale_max * _W
    ink = COLORS["text_primary"]
    soft = COLORS["text_secondary"]
    mark = COLORS["high_risk"]

    def window(at: float) -> str:
        x, y, s = x0 + w * at, wall + h * 0.25, h * 0.34
        return (
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}"/>'
            f'<path d="M{x + s / 2:.1f} {y:.1f}v{s:.1f}M{x:.1f} {y + s / 2:.1f}h{s:.1f}" stroke-width=".8"/>'
        )

    house = (
        f'<g fill="none" stroke="{ink}" stroke-width="2" stroke-linejoin="round">'
        f'<path d="M{x0} {_GROUND}V{wall:.1f}L{x0 + w / 2:.1f} {roof:.1f}L{x1:.1f} {wall:.1f}V{_GROUND}Z"/>'
        f'<path d="M{x0} {wall:.1f}H{x1:.1f}" stroke-width="1"/>{window(0.12)}{window(0.74)}'
        f'<rect x="{x0 + w * 0.45:.1f}" y="{wall + h * 0.35:.1f}" width="{w * 0.1:.1f}" height="{h * 0.65:.1f}"/></g>'
    )
    strip = f'<rect x="{x0}" y="{_GROUND - max(h * 0.16, 6):.1f}" width="{max(down, 2):.1f}" height="{max(h * 0.16, 6):.1f}" fill="{mark}"/>'
    guides = (
        f'<g stroke-dasharray="4 4" stroke-width="1"><line x1="{x0 + down:.1f}" x2="{x0 + down:.1f}" y1="{_GROUND}" y2="418" stroke="{mark}"/>'
        f'<line x1="{x1:.1f}" x2="{x1:.1f}" y1="{_GROUND}" y2="374" stroke="{soft}"/>'
        f'<line x1="{x0}" x2="{x0}" y1="{_GROUND}" y2="418" stroke="{soft}"/></g>'
    )
    step = 2_000_000 if scale_max > 6_000_000 else 1_000_000
    ruler = f'<line x1="{_LEFT}" x2="{_LEFT + _W}" y1="456" y2="456" stroke="{soft}"/>'
    tick = 0
    while tick <= scale_max:
        x = _LEFT + tick / scale_max * _W
        ruler += (
            f'<line x1="{x:.1f}" x2="{x:.1f}" y1="450" y2="462" stroke="{soft}"/>'
            f'<text class="shai-ritning-s" x="{x:.1f}" y="478" text-anchor="middle" fill="{soft}">{tick // 1_000_000}</text>'
        )
        tick += step
    ruler += f'<text class="shai-ritning-s" x="{_LEFT + _W + 14}" y="460" fill="{soft}">{escape(tick_unit)}</text>'
    return (
        f'<div class="shai-ritning"><svg viewBox="0 0 860 490" role="img" aria-label="{escape(aria_label)}">'
        f"{house}{strip}{guides}{_dim(x0, x1, 366, price_label, price_sub, ink)}"
        f"{_dim(x0, x0 + down, 410, down_label, down_sub, mark)}{ruler}</svg></div>"
    )
