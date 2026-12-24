"""The sparår ruler: two saving times on one fixed scale.

The villa and apartment columns already give both saving times as figures, and
a reader comparing "20,8 år" with "10,2 år" has to do the arithmetic to see
that one is twice the other. Drawn on a shared ruler the ratio is the picture,
which is the whole point of putting the two price types side by side.

The scale is fixed at 0 to 25 years rather than fitted to the pair. A scale
that rescales itself makes every comparison look the same: Stockholm and
Pajala would both show one long bar and one short one, and the length would
stop meaning years. Anything past the end is drawn to the edge with an open
arrow and its figure outside, so an off-scale value reads as off-scale instead
of as 25.

Lives beside ``ritning.py`` and speaks the same language: white line work, DM
Mono figures, dimension ticks. It is a separate module because
``sections.py`` is near the project's 400-line limit and because the ruler is
geometry with no Streamlit in it, which is what makes it testable.
"""

from __future__ import annotations

from html import escape

import streamlit as st

from src.ui.labels import L
from src.ui.tokens import COLORS

#: Years at the right-hand end. Twenty-five is a working lifetime of saving;
#: past it the difference between two numbers stops being a plan.
SCALE_YEARS = 25

_W = 620  # drawing width that equals SCALE_YEARS
_LEFT = 150  # room for the row names, which sit outside the bars
_TOP = 26
_ROW = 44
_BAR = 18


def _bar_row(
    *,
    index: int,
    name: str,
    years: float,
    selected: bool,
    value_label: str,
) -> str:
    """One named bar, filled when it is the price type the page is showing."""
    y = _TOP + index * _ROW
    over = years > SCALE_YEARS
    width = _W if over else max(years / SCALE_YEARS * _W, 1.5)
    ink = COLORS["text_primary"]
    soft = COLORS["text_secondary"]
    colour = COLORS["accent"] if selected else soft

    # Selected is a fill, unselected an outline. The row name carries the
    # identity either way, so the fill is never the only thing distinguishing
    # them: it marks which price type the rest of the page is currently using.
    body = (
        f'<rect x="{_LEFT}" y="{y}" width="{width:.1f}" height="{_BAR}" '
        f'fill="{colour}" fill-opacity="{0.9 if selected else 0.18}" '
        f'stroke="{colour}" stroke-width="1.4"/>'
    )
    # An open caret at the edge, so a bar that ran out of ruler says so.
    if over:
        tip = _LEFT + _W
        body += (
            f'<path d="M{tip + 4} {y + 2}l8 {_BAR / 2 - 2:.0f}l-8 {_BAR / 2 - 2:.0f}" '
            f'fill="none" stroke="{colour}" stroke-width="1.6"/>'
        )

    label_x = _LEFT + width + (22 if over else 10)
    return (
        f'<text class="shai-ritning-s" x="{_LEFT - 12}" y="{y + _BAR - 4}" '
        f'text-anchor="end" fill="{ink}">{escape(name)}</text>'
        f"{body}"
        f'<text class="shai-ritning-m" x="{label_x:.1f}" y="{y + _BAR - 4}" '
        f'fill="{colour}">{escape(value_label)}</text>'
    )


def savings_ruler(
    *,
    rows: list[dict],
    tick_unit: str,
    aria_label: str,
) -> str:
    """Return the ruler as SVG.

    Args:
        rows: One dict per bar, with ``name``, ``years``, ``selected`` and
            ``value_label``. Two in practice, but nothing here assumes it.
        tick_unit: Written once at the right-hand end of the axis.
        aria_label: The whole picture in a sentence, for a screen reader.

    Returns:
        A ``<div class="shai-ritning">`` wrapping one ``<svg>``. Render it with
        ``st.markdown(..., unsafe_allow_html=True)``; ``st.html`` strips ``svg``.
    """
    soft = COLORS["text_secondary"]
    height = _TOP + len(rows) * _ROW + 44

    bars = "".join(
        _bar_row(
            index=i,
            name=row["name"],
            years=row["years"],
            selected=row["selected"],
            value_label=row["value_label"],
        )
        for i, row in enumerate(rows)
    )

    axis_y = _TOP + len(rows) * _ROW + 6
    axis = f'<line x1="{_LEFT}" x2="{_LEFT + _W}" y1="{axis_y}" y2="{axis_y}" stroke="{soft}"/>'
    for tick in range(0, SCALE_YEARS + 1, 5):
        x = _LEFT + tick / SCALE_YEARS * _W
        axis += (
            f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{axis_y - 5}" y2="{axis_y + 5}" stroke="{soft}"/>'
            f'<text class="shai-ritning-s" x="{x:.1f}" y="{axis_y + 22}" '
            f'text-anchor="middle" fill="{soft}">{tick}</text>'
        )
    axis += (
        f'<text class="shai-ritning-s" x="{_LEFT + _W + 14}" y="{axis_y + 5}" '
        f'fill="{soft}">{escape(tick_unit)}</text>'
    )

    return (
        f'<div class="shai-ritning"><svg viewBox="0 0 {_LEFT + _W + 70} {height}" '
        f'role="img" aria-label="{escape(aria_label)}">{bars}{axis}</svg></div>'
    )


def _sv(years: float) -> str:
    """A saving time as Swedish prose: one decimal, decimal comma."""
    return f"{years:.1f}".replace(".", ",")


def _row(name: str, years: float, *, selected: bool) -> dict:
    """One bar, with its figure already written out.

    The two label keys are spelled out rather than chosen into a variable so
    `tests/test_no_inline_copy.py` can still see that both are used. A computed
    key reads as an orphaned label to that guard, which is the guard working.
    """
    years = float(years)
    label = (
        L("ki.sparar_over_skalan", v0=_sv(years))
        if years > SCALE_YEARS
        else L("ki.sparar_ar", v0=_sv(years))
    )
    return {"name": name, "years": years, "selected": selected, "value_label": label}


def render_savings_ruler(
    villa_years: float, br_years: float, *, use_bostadsratt: bool
) -> None:
    """Draw the two saving times under the villa and apartment columns.

    Takes the two numbers rather than the page context: the ruler has no
    opinion about where they came from, and this keeps it callable from a test
    without building a `Context`.
    """
    st.markdown(
        savings_ruler(
            rows=[
                _row(L("ki.smahus_villa"), villa_years, selected=not use_bostadsratt),
                _row(L("ki.bostadsratt"), br_years, selected=use_bostadsratt),
            ],
            tick_unit=L("ki.sparar_skala"),
            aria_label=L("ki.sparar_alt", v0=_sv(villa_years), v1=_sv(br_years)),
        ),
        unsafe_allow_html=True,
    )
    st.caption(L("ki.sparar_bildtext"))
