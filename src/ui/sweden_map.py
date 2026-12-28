"""Sweden as inline SVG: 290 paths the page can colour, animate and highlight.

Not the Folium map. Sida 01 needs pan, zoom, tiles and labels, and pays for
them with an iframe and a Leaflet bundle. The start page needs none of that:
it needs a shape of Sweden that appears instantly, takes the blueprint
palette, and can be animated and highlighted in CSS. Inline paths give all
three, with no component, no tiles and no new dependency.

**Two caches, deliberately separate.** The projected geometry never changes,
so it is computed once for the life of the process. The coloured sheet changes
only with the year, so it is cached per year. The selected municipality
changes on every interaction, and re-emitting 290 paths for each would throw
away both caches, so the highlight is a four-line stylesheet keyed on the
municipality code instead.

The projection is equirectangular with longitude squeezed by cos of the mean
latitude. For one country at this size the error is invisible, and it costs
no dependency.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd
import streamlit as st

from src.ui.tokens import COLORS

GEOJSON_PATH = Path(__file__).resolve().parents[2] / "data" / "geo" / "kommuner.geojson"

#: viewBox of the emitted SVG. Sweden is about twice as tall as it is wide.
WIDTH, HEIGHT = 460, 1000

#: Coordinates are rounded to whole user units. At this size a unit is roughly
#: 1.5 km, finer than a 300px rendering can show, and it halves the payload.
PRECISION = 0

#: Two thinnings, both chosen so that nothing a reader could see is removed.
#: The map is drawn about 185 units wide, so one user unit is well under a
#: device pixel: a vertex that moves the outline by less than this cannot
#: change which pixels are painted, and an island smaller than this cannot be
#: painted at all. Together they take the markup from 170 KB to well under
#: half that, which matters because it is inlined into every page load.
MIN_STEP = 1.2
MIN_RING = 2.0

CLASS_FILL = {
    "lag": COLORS["low_risk"],
    "medel": COLORS["medium_risk"],
    "hog": COLORS["high_risk"],
}


@st.cache_resource(show_spinner=False)
def _geometry() -> tuple[list[tuple[str, str]], dict[str, tuple[float, float]]]:
    """Projected paths in north-to-south order, and a centre for each.

    `cache_resource` rather than `cache_data`: this is derived from a file that
    ships with the app and is identical for every session, so there is no
    reason to keep a copy per session.
    """
    geo = json.loads(GEOJSON_PATH.read_text(encoding="utf-8"))
    features = geo["features"]

    lons: list[float] = []
    lats: list[float] = []
    for feature in features:
        for ring in _rings(feature):
            for lon, lat in ring:
                lons.append(lon)
                lats.append(lat)

    squeeze = math.cos(math.radians((min(lats) + max(lats)) / 2))
    xs = [lon * squeeze for lon in lons]
    x0, x1, y1 = min(xs), max(xs), max(lats)
    scale = min(WIDTH / (x1 - x0), HEIGHT / (max(lats) - min(lats)))
    pad = (WIDTH - (x1 - x0) * scale) / 2

    out: list[tuple[float, str, str]] = []
    centres: dict[str, tuple[float, float]] = {}
    for feature in features:
        code = str(feature["properties"].get("id", "")).zfill(4)
        parts = []
        northmost = HEIGHT
        box = [WIDTH, HEIGHT, 0.0, 0.0]
        for ring in _rings(feature):
            projected = []
            for lon, lat in ring:
                px = (lon * squeeze - x0) * scale + pad
                py = (y1 - lat) * scale
                northmost = min(northmost, py)
                box = [min(box[0], px), min(box[1], py), max(box[2], px), max(box[3], py)]
                projected.append((px, py))

            kept = _thin(projected)
            if len(kept) < 3 or _span(kept) < MIN_RING:
                continue
            parts.append(
                "M"
                + "L".join(f"{px:.{PRECISION}f} {py:.{PRECISION}f}" for px, py in kept)
                + "Z"
            )
        if parts:
            out.append((northmost, code, "".join(parts)))
            centres[code] = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)

    # Sorted north to south, which is the order the sheet inks itself in. The
    # file's own order is arbitrary, and animating in it looks like noise.
    return [(code, d) for _, code, d in sorted(out)], centres


def _thin(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Drop vertices closer together than a pixel can resolve.

    Distance from the last kept point, not from the original line, so this
    cannot accumulate drift the way a naive every-other-point filter does:
    each kept vertex is within `MIN_STEP` of the one before it, and the last
    point is always kept so the ring still closes where it started.
    """
    if len(points) < 3:
        return points
    kept = [points[0]]
    for px, py in points[1:-1]:
        lx, ly = kept[-1]
        if abs(px - lx) >= MIN_STEP or abs(py - ly) >= MIN_STEP:
            kept.append((px, py))
    kept.append(points[-1])
    return kept


def _span(points: list[tuple[float, float]]) -> float:
    """The longer side of a ring's bounding box, in user units."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return max(max(xs) - min(xs), max(ys) - min(ys))


def _rings(feature: dict) -> list[list[tuple[float, float]]]:
    """Every coordinate ring of a Polygon or MultiPolygon, flattened."""
    geometry = feature["geometry"]
    polygons = (
        [geometry["coordinates"]]
        if geometry["type"] == "Polygon"
        else geometry["coordinates"]
    )
    return [ring for polygon in polygons for ring in polygon]


@st.cache_data(show_spinner=False)
def _sheet(year: int, classes: tuple[tuple[str, str], ...]) -> str:
    """The coloured map for one year, without any selection.

    `classes` is passed in rather than read here so the cache key states
    exactly what the picture depends on: change a risk class and the map is
    rebuilt, change nothing and it is not.
    """
    by_code = dict(classes)
    paths = []
    for index, (code, d) in enumerate(_geometry()[0]):
        fill = CLASS_FILL.get(by_code.get(code, ""), COLORS["card_bg"])
        # `_geometry` returns them north to south, so the index is the delay.
        paths.append(
            f'<path data-code="{code}" fill="{fill}" '
            f'style="animation-delay:{index * 4}ms" d="{d}"/>'
        )
    return "".join(paths)


def sweden_svg(frame: pd.DataFrame, *, selected_code: str | None, label: str) -> str:
    """Return the map as one `<svg>`, with `selected_code` picked out.

    Args:
        frame: One year of the ranked panel; needs `region_code` and `risk_c`.
        selected_code: Municipality to highlight, or None for none.
        label: What the whole picture says, for a screen reader. The map is one
            image to assistive technology, not 290 of them: the figures it
            shows are stated in text beside it, and announcing every
            municipality would bury them.

    Returns:
        An `<svg>` wrapped in `.shai-swe`, with a small stylesheet for the
        highlight so the body of the map stays cached between selections.
    """
    classes = tuple(
        (str(code).zfill(4), str(risk))
        for code, risk in zip(frame["region_code"], frame["risk_c"])
    )
    year = int(frame["year"].iloc[0]) if len(frame) else 0
    body = _sheet(year, classes)

    highlight, marker = "", ""
    if selected_code:
        code = str(selected_code).zfill(4)
        highlight = (
            "<style>"
            f'.shai-swe path[data-code="{code}"]{{'
            f"stroke:{COLORS['accent']};stroke-width:2;fill-opacity:1}}"
            f'.shai-swe:has(path[data-code="{code}"]) path:not([data-code="{code}"])'
            "{fill-opacity:.4}"
            "</style>"
        )
        centre = _geometry()[1].get(code)
        if centre:
            # A ring, because the outline alone is not enough. Lidingö is an
            # island of a few square kilometres: at the size this map is drawn
            # its whole shape is about two pixels, so a stroke on it is
            # invisible and the selection appears to do nothing. The ring is a
            # fixed size in user units, so the smallest municipality is as
            # findable as the largest.
            marker = (
                f'<circle cx="{centre[0]:.0f}" cy="{centre[1]:.0f}" r="16" '
                f'fill="none" stroke="{COLORS["accent"]}" stroke-width="3" '
                'vector-effect="non-scaling-stroke" class="shai-swe-pin"/>'
            )
    return (
        f'<div class="shai-swe">{highlight}'
        f'<svg viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
        f'aria-label="{label}">{body}{marker}</svg></div>'
    )
