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
Mono figures, dimension ticks, and the same two-variant trick: a wide drawing
and a narrow one, each laid out with its own type size, with CSS showing
whichever suits the width. On a phone the row names move above their bars,
because 150 units of margin for them leaves too little ruler to read.

It is a separate module because ``sections.py`` is near the project's 400-line
limit and because the ruler is geometry with no Streamlit in it, which is what
makes it testable.
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape

import streamlit as st

from src.ui.labels import L
from src.ui.tokens import COLORS

#: Years at the right-hand end. Twenty-five is a working lifetime of saving;
#: past it the difference between two numbers stops being a plan.
SCALE_YEARS = 25

#: Advance width of one DM Mono glyph, as a fraction of the font size.
_CHAR = 0.593


@dataclass(frozen=True)
class Geometry:
    """Where the ruler puts things, at one particular width.

    ``names_above`` is the only structural difference between the two: on a
    phone a 150 unit margin for "Småhus (villa)" would leave under half the
    width for the ruler itself, so the name goes above its bar instead.
    """

    name: str
    width: float
    bar: float
    left: float
    top: float
    row: float
    height: float
    label: float
    names_above: bool


WIDE = Geometry(name="wide", width=840, bar=620, left=150, top=26, row=44,
                height=18, label=12, names_above=False)
NARROW = Geometry(name="narrow", width=400, bar=330, left=14, top=18, row=52,
                  height=16, label=11, names_above=True)


def _bar_row(g: Geometry, index: int, row: dict) -> str:
    """One named bar, filled when it is the price type the page is showing."""
    top = g.top + index * g.row
    y = top + (g.label * 1.5 if g.names_above else 0)
    over = row["years"] > SCALE_YEARS
    width = g.bar if over else max(row["years"] / SCALE_YEARS * g.bar, 1.5)
    ink, soft = COLORS["text_primary"], COLORS["text_secondary"]
    colour = COLORS["accent"] if row["selected"] else soft
    style = f"font-size:{g.label}px"

    # Selected is a fill, unselected an outline. The row name carries the
    # identity either way, so the fill is never the only thing distinguishing
    # them: it marks which price type the rest of the page is currently using.
    body = (
        f'<rect x="{g.left}" y="{y}" width="{width:.1f}" height="{g.height}" '
        f'fill="{colour}" fill-opacity="{0.9 if row["selected"] else 0.18}" '
        f'stroke="{colour}" stroke-width="1.4"/>'
    )
    # An open caret at the edge, so a bar that ran out of ruler says so.
    if over:
        tip = g.left + g.bar
        body += (
            f'<path d="M{tip + 4} {y + 2}l8 {g.height / 2 - 2:.0f}l-8 {g.height / 2 - 2:.0f}" '
            f'fill="none" stroke="{colour}" stroke-width="1.6"/>'
        )

    baseline = y + g.height - g.label * 0.3
    if g.names_above:
        name = (
            f'<text class="shai-ritning-s" style="{style}" x="{g.left}" '
            f'y="{top + g.label:.1f}" fill="{ink}">{escape(row["name"])}</text>'
        )
    else:
        name = (
            f'<text class="shai-ritning-s" style="{style}" x="{g.left - 12}" '
            f'y="{baseline:.1f}" text-anchor="end" fill="{ink}">{escape(row["name"])}</text>'
        )

    # The figure sits after the bar unless that would run off the edge, in
    # which case it goes inside it. A long bar and a long figure is exactly
    # the case the narrow drawing meets first.
    figure = row["value_label"]
    after = g.left + width + (g.label * 1.8 if over else g.label * 0.8)
    if after + len(figure) * _CHAR * g.label > g.width - 4:
        anchor, fx, fill = "end", g.left + width - g.label * 0.5, COLORS["bg"]
    else:
        anchor, fx, fill = "start", after, colour
    value = (
        f'<text class="shai-ritning-m" style="{style}" x="{fx:.1f}" y="{baseline:.1f}" '
        f'text-anchor="{anchor}" fill="{fill}">{escape(figure)}</text>'
    )
    return name + body + value


def savings_ruler(
    g: Geometry,
    *,
    rows: list[dict],
    tick_unit: str,
    aria_label: str,
) -> str:
    """Return one ruler as SVG, laid out for the given geometry.

    Args:
        g: Which of the two widths to draw.
        rows: One dict per bar, with ``name``, ``years``, ``selected`` and
            ``value_label``. Two in practice, but nothing here assumes it.
        tick_unit: Written once at the right-hand end of the axis.
        aria_label: The whole picture in a sentence, for a screen reader.
    """
    soft = COLORS["text_secondary"]
    name_room = g.label * 1.5 if g.names_above else 0
    axis_y = g.top + len(rows) * g.row + name_room - g.row + g.height + g.label * 1.4
    height = axis_y + g.label * 3

    bars = "".join(_bar_row(g, i, row) for i, row in enumerate(rows))

    style = f"font-size:{g.label}px"
    axis = (
        f'<line x1="{g.left}" x2="{g.left + g.bar}" y1="{axis_y:.1f}" '
        f'y2="{axis_y:.1f}" stroke="{soft}"/>'
    )
    for tick in range(0, SCALE_YEARS + 1, 5):
        x = g.left + tick / SCALE_YEARS * g.bar
        axis += (
            f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{axis_y - g.label * 0.4:.1f}" '
            f'y2="{axis_y + g.label * 0.4:.1f}" stroke="{soft}"/>'
            f'<text class="shai-ritning-s" style="{style}" x="{x:.1f}" '
            f'y="{axis_y + g.label * 1.8:.1f}" text-anchor="middle" fill="{soft}">{tick}</text>'
        )
    axis += (
        f'<text class="shai-ritning-s" style="{style}" x="{g.left + g.bar + g.label:.1f}" '
        f'y="{axis_y + g.label * 0.4:.1f}" fill="{soft}">{escape(tick_unit)}</text>'
    )

    return (
        f'<svg class="shai-ritning-{g.name}" viewBox="0 0 {g.width:.0f} {height:.0f}" '
        f'role="img" aria-label="{escape(aria_label)}">{bars}{axis}</svg>'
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
    rows = [
        _row(L("ki.smahus_villa"), villa_years, selected=not use_bostadsratt),
        _row(L("ki.bostadsratt"), br_years, selected=use_bostadsratt),
    ]
    both = "".join(
        savings_ruler(
            g,
            rows=rows,
            tick_unit=L("ki.sparar_skala"),
            aria_label=L("ki.sparar_alt", v0=_sv(villa_years), v1=_sv(br_years)),
        )
        for g in (WIDE, NARROW)
    )
    # Both widths go out; CSS shows one. Hiding the other also removes it from
    # the accessibility tree, so the description is announced once.
    st.markdown(f'<div class="shai-ritning">{both}</div>', unsafe_allow_html=True)
    st.caption(L("ki.sparar_bildtext"))
