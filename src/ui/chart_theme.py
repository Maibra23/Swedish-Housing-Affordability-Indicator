"""Shared Plotly chart theme for SHAI dashboard.

Ensures all charts have consistent fonts, colors, grids, tooltips, and margins
matching the KRI design system.
"""

from __future__ import annotations

from src.ui.css import COLORS

#: Font stacks for chart text, quoted. A multi-word family name must be quoted
#: or CSS drops the declaration, and Plotly then measures label widths in one
#: font and draws them in another, about 18 % wider: axis labels, legend entries
#: and annotations ran past the space reserved for them and were cut at the
#: chart edge, worst on a phone. Quoted, measurement and drawing agree.
CHART_FONT = "'Work Sans', sans-serif"
MONO_FONT = "'DM Mono', monospace"

#: Series colours, for charts where a colour is an identity and not a value.
#:
#: The first four are tokens. The last four were a purple, a coral, a teal and a
#: second blue left from the light palette: the teal was a green, which the
#: release rules out, and none of them had been checked against the panel they
#: are now drawn on. They are regenerated at chosen hues, each lightened until
#: it clears 3:1 against `card_bg`, which is where a 2px stroke stays visible.
#:
#: Lightness is staggered as deliberately as hue. Four colours that differ only
#: in hue are one grey to a reader who cannot separate them, and the pairs this
#: app actually draws together (0 with 4 on Sida 02, and 6, 0 and 5 side by side
#: on Sida 03) are the pairs that had to be furthest apart. Nothing falls in the
#: green band; `tests/test_design_tokens.py` holds the classes and the scale to
#: that, and `test_chart_theme_guard.py` holds every entry here to 3:1.
CHART_PALETTE = [
    "#A9D3F5",  # pale blue, secondary (207 deg, 6.76:1 on the panel)
    "#8EC5F0",  # blue, low risk (206 deg, 5.78:1)
    "#FFD84D",  # gold, accent (47 deg, 7.70:1)
    "#F39A72",  # orange, high risk (19 deg, 4.91:1)
    "#BC98E5",  # violet (268 deg, 4.44:1)
    "#DEB274",  # amber (35 deg, 5.44:1)
    "#DE73AC",  # pink (328 deg, 3.63:1)
    "#8FCEDE",  # cyan (192 deg, 6.11:1)
]


def get_chart_layout(
    title: str = "",
    height: int = 400,
    xaxis_title: str = "",
    yaxis_title: str = "",
    showlegend: bool = True,
) -> dict:
    """Return a Plotly layout dict matching the KRI theme.

    Args:
        title: Chart title text.
        height: Chart height in px.
        xaxis_title: X-axis label.
        yaxis_title: Y-axis label.
        showlegend: Whether to show the legend.
    """
    layout = {
        # Decimal comma and a space between thousands, as everywhere else on the
        # site. Plotly's default printed axis ticks as "0.8" and hover values as
        # "1,234.5" next to KPI cards reading "0,8".
        "separators": ", ",
        "font": {
            "family": CHART_FONT,
            "size": 12,
            "color": COLORS["text_primary"],
        },
        "plot_bgcolor": COLORS["card_bg"],
        "paper_bgcolor": COLORS["card_bg"],
        "margin": {"l": 50, "r": 20, "t": 40 if title else 20, "b": 50},
        "height": height,
        "showlegend": showlegend,
        # automargin on both axes: tick labels and axis titles take the room
        # they need instead of being cut at the figure edge, which on a narrow
        # screen is where long category names (regime names) ended up.
        "xaxis": {
            "automargin": True,
            "gridcolor": COLORS["grid"],
            "zeroline": False,
            "linecolor": COLORS["grid"],
            "title": {
                "text": xaxis_title,
                "font": {"size": 12, "color": COLORS["text_secondary"]},
            } if xaxis_title else None,
        },
        "yaxis": {
            "automargin": True,
            "gridcolor": COLORS["grid"],
            "griddash": "dot",
            "zeroline": False,
            "linecolor": COLORS["grid"],
            "title": {
                "text": yaxis_title,
                "font": {"size": 12, "color": COLORS["text_secondary"]},
            } if yaxis_title else None,
        },
        "hoverlabel": {
            "bgcolor": COLORS["primary"],
            "bordercolor": COLORS["primary"],
            "font": {
                "family": CHART_FONT,
                "size": 12,
                "color": "#FFFFFF",
            },
        },
    }

    if title:
        layout["title"] = {
            "text": title,
            "font": {"size": 15, "color": COLORS["text_primary"]},
            "x": 0.02,
            "xanchor": "left",
        }

    if showlegend:
        layout["legend"] = {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "left",
            "x": 0,
            "font": {"size": 11},
        }

    return layout


#: Vertical gap, in px, between a bar's name and the top edge of its bar.
_BAR_NAME_OFFSET_PX = 4


def bar_names_above(fig, names: list[str], bar_width: float) -> None:
    """Write each horizontal bar's name above the bar instead of on the y-axis.

    A category label on the y-axis takes its width out of the plot. Plotly's
    `automargin` grows the margin to fit, but only while enough plot is left,
    so on a phone a long label is cut from the left: "Högsta pris inkomsten
    bär" rendered as "sta pris inkomsten bär" at 360 px. Text above the bar
    starts at the plot's left edge and uses the plot's full width, so it fits
    at any width the bars themselves fit.

    Modifies `fig` in place, as Plotly's own `update_layout` does.

    Args:
        fig: A figure whose bars are horizontal and whose y categories are
            exactly `names`, in order.
        names: The category labels, as passed to the trace's `y`.
        bar_width: The trace's bar `width`, in category units, so the label
            clears the bar regardless of chart height.
    """
    fig.update_yaxes(showticklabels=False, automargin=False)
    for index, name in enumerate(names):
        fig.add_annotation(
            # Category axes place category i at y = i, so the bar's top edge is
            # half a bar width above it.
            x=0, xref="paper", xanchor="left",
            y=index + bar_width / 2, yref="y", yanchor="bottom",
            yshift=_BAR_NAME_OFFSET_PX,
            text=name, showarrow=False, align="left",
            font=dict(size=12, color=COLORS["text_secondary"]),
        )
