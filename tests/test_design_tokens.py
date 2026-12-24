"""Every token that carries meaning must be legible on both blueprint grounds.

The Ritning palette was chosen against two backgrounds, not one: `bg` is the
sheet the page sits on and `card_bg` is the panel most text actually sits on, a
shade lighter. A colour picked against the sheet alone can lose most of a point
of contrast by the time it is drawn inside a panel, which is exactly where the
class words, the KPI figures and the table cells live.

So each colour is checked against **both**, and the lower of the two is what has
to clear the bar. The thresholds are WCAG 2.1: 4.5:1 for text, and 3:1 for a
non-text mark whose colour carries information, which is what `border` is doing
when it separates one panel from the next.

`low_risk`, `medium_risk` and `high_risk` are measured as text because that is
how they appear in the risk pills and the ranking tables. Colour never carries
the class on its own, the word is always beside it, but an illegible word is not
redeemed by being correctly coloured.

Decorative marks are out of scope by design: the 24 and 120 px grid lines are
white at 3.5 % and 7 %, far below any text threshold, and they carry nothing.
"""

from __future__ import annotations

import colorsys

import pytest

from src.ui.tokens import COLORS, DIVERGING_SCALE

#: Tokens read as text, and so held to 4.5:1.
TEXT_TOKENS = (
    "text_primary",
    "text_secondary",
    "text_tertiary",
    "low_risk",
    "medium_risk",
    "high_risk",
    "accent",
)

#: Tokens drawn as marks that carry meaning, held to 3:1.
UI_TOKENS = ("border",)

#: The two grounds every one of them has to work on.
GROUNDS = ("bg", "card_bg")

TEXT_RATIO = 4.5
UI_RATIO = 3.0


def _luminance(colour: str) -> float:
    channels = [int(colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _hue(colour: str) -> float:
    """Hue in degrees, 0 to 360. Red is 0, green around 120, blue around 240."""
    r, g, b = (int(colour[i : i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hsv(r, g, b)[0] * 360


def contrast(a: str, b: str) -> float:
    """WCAG contrast ratio between two `#RRGGBB` colours, 1:1 to 21:1."""
    high, low = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def test_the_contrast_helper_agrees_with_the_known_extremes() -> None:
    """A ratio function that is quietly wrong would pass every test below it."""
    assert contrast("#FFFFFF", "#000000") == pytest.approx(21.0, abs=0.01)
    assert contrast("#16385C", "#16385C") == pytest.approx(1.0, abs=0.01)


@pytest.mark.parametrize("ground", GROUNDS)
@pytest.mark.parametrize("token", TEXT_TOKENS)
def test_text_tokens_clear_4_5_to_1(token: str, ground: str) -> None:
    ratio = contrast(COLORS[token], COLORS[ground])
    assert ratio >= TEXT_RATIO, (
        f"{token} ({COLORS[token]}) is {ratio:.2f}:1 on {ground} ({COLORS[ground]}), "
        f"below the {TEXT_RATIO}:1 a reader needs"
    )


@pytest.mark.parametrize("ground", GROUNDS)
@pytest.mark.parametrize("token", UI_TOKENS)
def test_ui_tokens_clear_3_to_1(token: str, ground: str) -> None:
    ratio = contrast(COLORS[token], COLORS[ground])
    assert ratio >= UI_RATIO, (
        f"{token} ({COLORS[token]}) is {ratio:.2f}:1 on {ground} ({COLORS[ground]}), "
        f"below the {UI_RATIO}:1 a meaningful mark needs"
    )


def test_the_three_classes_are_separated_by_hue_not_lightness() -> None:
    """How the classes are told apart, stated as a measurement.

    They are not separated by lightness: the pairs sit at 1.18:1, 1.36:1 and
    1.60:1 against each other, all far below any text threshold. That is
    deliberate. Three classes at three lightnesses would read as a ramp, and a
    ramp invites "how far along is this one" when the answer is a class. They
    are separated by hue instead, which is why the next test matters more than
    this one: hue is the channel colour-blind readers lose first.
    """
    pairs = (("low_risk", "medium_risk"), ("low_risk", "high_risk"), ("medium_risk", "high_risk"))
    for first, second in pairs:
        gap = abs(_hue(COLORS[first]) - _hue(COLORS[second]))
        gap = min(gap, 360 - gap)
        assert gap >= 25, (
            f"{first} ({COLORS[first]}) and {second} ({COLORS[second]}) are only "
            f"{gap:.0f} degrees apart on the hue circle"
        )


def test_every_class_has_a_word_beside_its_colour() -> None:
    """The colours are a hue scale, so the word is what actually carries the class.

    This is the mitigation the palette depends on, so it is asserted rather than
    assumed: remove the words and the previous test's hue separation is all a
    colour-blind reader has left, which is not enough.
    """
    from src.ui.labels import SWEDISH_LABELS

    for key, word in (
        ("rv.riskklass_lag", "Låg"),
        ("rv.riskklass_medel", "Medel"),
        ("rv.riskklass_hog", "Hög"),
    ):
        assert SWEDISH_LABELS.get(key) == word, f"the class word for {key} is missing or changed"


def test_no_class_or_scale_colour_is_green() -> None:
    """The release rules out a red-to-green scale, and green is the half that is testable.

    "Not red" is not a useful assertion here: the warm end is a deliberate
    salmon orange at 19 degrees, and any threshold that called that red would
    have to call most oranges red too. Green is the half the rule is really
    about, and it is unambiguous on the hue circle: 75 to 165 degrees. The
    blueprint runs blue at 206 through sand at 47 to orange at 17, so it never
    enters that band at either end or in the middle.
    """
    for value in [COLORS[t] for t in ("low_risk", "medium_risk", "high_risk")] + list(
        DIVERGING_SCALE
    ):
        hue = _hue(value)
        assert not 75 <= hue <= 165, f"{value} is a green at {hue:.0f} degrees"


def test_the_scale_runs_cool_to_warm_without_turning_over() -> None:
    """Low risk is the blue end and high risk the orange end, in that order.

    The scale is read left to right under the map. If an edit reversed it, every
    colour on the page would still clear contrast and every word would still be
    correct, and the map would mean the opposite of what the legend says.
    """
    cool, warm = _hue(DIVERGING_SCALE[0]), _hue(DIVERGING_SCALE[-1])
    assert cool > 165, f"the low-risk end {DIVERGING_SCALE[0]} is not a blue ({cool:.0f} degrees)"
    assert warm < 45, f"the high-risk end {DIVERGING_SCALE[-1]} is not a warm ({warm:.0f} degrees)"
    assert _hue(COLORS["low_risk"]) > 165, "the low_risk token has left the blue end"
    assert _hue(COLORS["high_risk"]) < 45, "the high_risk token has left the warm end"
