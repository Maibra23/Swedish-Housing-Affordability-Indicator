# Changelog

Notable changes to SHAI. Dates are the day the work landed on `main`.

## 1.3.0 — the Ritning release

The design plan called this "v1.0", meaning the first release of the identity
rather than of the software. The package version has been 1.3.0 since before
this work, and `pyproject.toml`, the README, the sidebar and the page footer
all say so, so the tag follows the version the app reports rather than
introducing a second numbering beside it.

The first release with an identity of its own. The whole app is a blueprint:
white line work on blueprint blue, inside a drawn frame, on a 24 and 120 px
grid. Nothing about the index changed. Values, the three formula versions, the
five mortgage regimes, the scenario logic, session state, widget keys and the
page numbering are all exactly as they were.

### The blueprint

- Every colour token moved at once, including the Streamlit theme, so tables,
  inputs and widget chrome turn blue with the page rather than staying light
  islands on a dark sheet.
- The diverging scale runs blue to orange. **There is no red-to-green scale
  left in the app, in colour or in words.** The map legend, the histogram and
  the scenario surface name their ends in the copy, so colour never carries a
  meaning on its own.
- The 21 county colours were regenerated rather than re-picked: each keeps its
  hue and is lightened until it clears 4:1 against the panel.
- The map keeps its Esri basemap, in the dark version.

### Kontantinsats

- **The house, drawn to scale.** Its width is the price and the orange strip is
  the down payment, each with a dimension line. The ruler ends at the highest
  småhus price of the year, so two kommuner can be compared by eye. It is
  redrawn whenever an input changes.
- **The sparår ruler.** The villa and apartment saving times on one scale fixed
  at 0 to 25 years, so the ratio between them is the picture rather than an
  arithmetic exercise. A value past the end runs to the edge with an open caret
  and its figure outside, so off-scale reads as off-scale.
- The five regime cards use the project's own KPI card instead of `st.metric`,
  which painted its deltas green and red from the Streamlit theme with no way
  to recolour them. Direction and sentiment are now separate, so the monthly
  cost shows its arrow without passing a verdict.

### Type

- **Work Sans** for text and headings, **DM Mono** for measurements, capital
  labels and table figures. Both SIL Open Font License 1.1, committed under
  `static/fonts` with the licence beside them and declared as
  `[[theme.fontFaces]]`.
- No font is fetched from Google at runtime, so the app renders the same
  offline and the first paint does not wait on a third party.

### Fixed

- The map tooltip was invisible: a lower-case `#ffffff` kept its white box
  while its text turned white.
- Streamlit's dark theme paints inline `code` green, which reached the footer
  version badge, the methodology formulas and the source-table variable names.
- Navigation labels were clipped in the sidebar: "Metodologi och källor"
  arrived as "Metodologi och källc" once the wider face was in place.
- A table whose numeric columns cannot shrink was cut off at the card edge
  rather than scrolling, which cost Sida 05 its whole Scenario column.

### Tests and CI

- `.github/workflows/ci.yml` runs the suite on every push and pull request.
- `tests/test_design_tokens.py` holds the palette to 4.5:1 for text and class
  colours and 3:1 for the border, against both the sheet and the panel, and
  pins the scale's direction and its distance from the green band.
- `tests/test_browser_render.py` now measures the navigation labels. It only
  ever measured clipping inside the main area, so a label cut in the chrome
  could pass with the whole suite green.
- `qa/screenshots.py` takes every page at 1440x900 and 390x844 for a release's
  before and after pair.
