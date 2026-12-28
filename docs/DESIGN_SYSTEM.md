# SHAI design system

What the code actually renders, as of Phase 3.

The previous version of this document described a Plotly `go.Scattergeo` map that
commit `4f98a23` had already replaced with Folium, and a `.lp-*` / `.riskklass-*` /
`.shai-*` class mix that T3.2 normalised away. A design document that disagrees with
the code is worse than no document: it is confidently wrong, and a reader has no way
to tell.

So this one is **checked**. `tests/test_design_system_doc.py` fails if a class listed
here is absent from the stylesheet, or a class in the stylesheet is absent here.

---

## 1. Where things live

| Module | Holds |
|--------|-------|
| `src/ui/tokens.py` | `COLORS`, `DIVERGING_SCALE` |
| `src/ui/formatting.py` | Swedish number formatting: decimal comma, true minus, `%` and `×` with their spacing |
| `src/ui/css_layout.py` | Custom properties, Streamlit chrome, sidebar |
| `src/ui/css_ritning.py` | Blueprint grid, drawn frame, dimension drawing |
| `src/ui/css_components.py` | Page header, card, pill, table, explanation, help, vintage |
| `src/ui/css_kpi.py` | KPI card, its compact variant, and the Streamlit metric widget |
| `src/ui/css_landing.py` | Hero, stat strip, weight bars, steps, nav cards, credibility |
| `src/ui/css_responsive.py` | Breakpoints and accessibility, plus the closing style tag |
| `src/ui/css.py` | Composes the above **in cascade order** and injects once |

**The order is load-bearing.** `css_layout.py` carries the opening `<style>` tag
so it stays first, and the responsive and accessibility overrides must come last or
equal-specificity rules above them win. `GLOBAL_CSS` concatenates the sheets in that
order. Do not sort them. There is no `@import`: the fonts are declared in
`.streamlit/config.toml` (see section 2a) rather than fetched at runtime.

**One injection point.** Streamlit re-runs a page top to bottom, so two `inject_css()`
calls means two style blocks racing to define the same rule. Guarded by
`tests/test_file_sizes.py`.

---

## 2. Tokens

| Token | Value |
|-------|-------|
| `primary` | `#0E2742` |
| `primary_light` | `#16385C` |
| `secondary` | `#A9D3F5` |
| `accent` | `#FFD84D` |
| `low_risk` | `#8EC5F0` |
| `medium_risk` | `#E8DDB5` |
| `high_risk` | `#F39A72` |
| `bg` | `#16385C` |
| `card_bg` | `#1B4066` |
| `text_primary` | `#FFFFFF` |
| `text_secondary` | `#C9D8E8` |
| `text_tertiary` | `#B4C7DA` |
| `border` | `#6E8DAF` |
| `grid` | `#35577C` |
| `hover` | `#26507B` |

`COLORS["accent"]` is also `primaryColor` in `.streamlit/config.toml`, which drives
Streamlit's own widget accents: pills, sliders, focus rings. Keep the two in step.
Before T3.12 `primaryColor` was the brand navy, which left a selected pill
indistinguishable from an unselected one.

**Diverging scale**, low risk to high: `#5FA8E0` `#8EC5F0` `#BFDDF2` `#F2EFE4` `#F7C9AE` `#F39A72` `#E06A3A`

The choropleth does **not** apply this scale at fixed breakpoints. See section 4.

### 2a. Type

| Role | Family | Weights |
|------|--------|---------|
| Headings and text | Work Sans | 300, 400, 600, 700 |
| Measurements, capital labels, table figures | DM Mono | 400, 500 |

Both are SIL Open Font License 1.1, taken from the `@fontsource/work-sans` and
`@fontsource/dm-mono` packages (5.3.1, latin subset) and committed to
`static/fonts/` with the licence text as `static/fonts/OFL.txt`. They are served
by `server.enableStaticServing` and declared as `[[theme.fontFaces]]` in
`.streamlit/config.toml`, one block per file, alongside `font`, `headingFont` and
`codeFont`. **No font is fetched from Google at runtime**, so the app renders the
same offline and the first paint does not wait on a third party.

Every family name is written quoted, in CSS and in `chart_theme.py` alike. An
unquoted multi-word name is invalid CSS, and Plotly then measures text in one
font and draws it in another: `tests/test_chart_text_fits.py` guards this.

---

## 3. Class inventory

Every `.shai-*` class in the composed stylesheet. 106 in total.

| Class | Purpose |
|-------|---------|
| `.shai-body` | Landing body copy. |
| `.shai-body-secondary` | Muted secondary paragraph. |
| `.shai-brand-mark` | Sidebar wordmark. |
| `.shai-brand-sub` | Sidebar sub-line (country, period). |
| `.shai-brand-title` | Sidebar product name. |
| `.shai-card` | Generic bordered container. |
| `.shai-card-header` | Card title row. |
| `.shai-card-light` | Card on the light landing ground. |
| `.shai-card-subtitle` | Card sub-line. |
| `.shai-card-tag` | Uppercase tag chip in a card header. |
| `.shai-card-title` | Card heading. |
| `.shai-control-label` | Sidebar control caption. |
| `.shai-cred` | Credibility strip. |
| `.shai-cred-meta` | Credibility meta line. |
| `.shai-explanation` | Prose under a bare number (T3.4). |
| `.shai-legend` | Chart legend drawn as page content, so it wraps at any width (Sida 02 county trends). |
| `.shai-legend-item` | One legend entry: swatch and name. |
| `.shai-legend-swatch` | The entry's line colour. |
| `.shai-map-legend` | The national map's colour scale, drawn under the map so it takes the map's width (Sida 01). |
| `.shai-map-legend-bar` | The gradient, with stops at the colormap's own index. |
| `.shai-map-legend-ticks` | Lowest score, median and highest score under the bar. |
| `.shai-map-legend-caption` | What the scale measures; wraps on a phone. |
| `.shai-mood-good` | KPI delta colour when the movement is good for *this* metric. |
| `.shai-mood-bad` | The same, when it is bad. |
| `.shai-mood-neutral` | The same, when the metric carries no direction. |
| `.shai-purpose` | "What this page is for", opening Sida 04 and 05. |
| `.shai-purpose-body` | Its prose paragraphs. |
| `.shai-purpose-when-label` | Heading above the list of situations. |
| `.shai-purpose-when` | The list itself. |
| `.shai-eyebrow` | Page-header eyebrow. |
| `.shai-flow-svg` | Index flow diagram. |
| `.shai-flow-svg-wrap` | Flow diagram wrapper. |
| `.shai-footer-note` | Page footer: source, vintage, version. |
| `.shai-header-meta` | Page-header right column (year display). |
| `.shai-headline` | Landing headline. |
| `.shai-help` | Glossary affordance wrapper (T3.5). |
| `.shai-help-mark` | The focusable question-mark button. |
| `.shai-help-pop` | Definition popover. |
| `.shai-hero` | Landing hero band. |
| `.shai-hero-eyebrow` | Hero eyebrow. Distinct from `.shai-eyebrow`, different type scale. |
| `.shai-hero-inner` | Hero content column. |
| `.shai-hero-lead` | Hero lead paragraph. |
| `.shai-interpret` | One line of the result interpretation panel. |
| `.shai-interpret--critical` | Interpretation line: blocking finding. |
| `.shai-interpret--good` | Interpretation line: result within guideline. |
| `.shai-interpret--note` | Interpretation line: context, no judgement. |
| `.shai-interpret--warning` | Interpretation line: caution. |
| `.shai-interpret-dot` | Severity marker on an interpretation line. |
| `.shai-kommun-name` | Municipality name cell. |
| `.shai-kpi-card` | KPI tile. |
| `.shai-kpi-card--compact` | KPI card at five across: smaller type, tighter padding, numbers kept on one line. |
| `.shai-kpi-card--tipped` | KPI tile carrying a tooltip. |
| `.shai-kpi-delta` | KPI change indicator. |
| `.shai-kpi-label` | KPI caption. |
| `.shai-kpi-unit` | KPI unit suffix. |
| `.shai-kpi-value` | KPI figure. |
| `.shai-nav-card` | Landing navigation card. |
| `.shai-nav-card-head` | Nav card header row. |
| `.shai-nav-desc` | Nav card description. |
| `.shai-nav-icon` | Nav card icon slot. |
| `.shai-nav-tag` | Nav card page tag. |
| `.shai-nav-title` | Nav card title. |
| `.shai-num` | Numeric cell or header. Right-aligned, tabular figures. |
| `.shai-page-header` | Page header band. |
| `.shai-page-subtitle` | Page subtitle. |
| `.shai-page-title` | Page title. |
| `.shai-rank-cell` | Ranking position cell. |
| `.shai-risk-legend` | Sidebar risk legend. |
| `.shai-risk-legend-dot` | Legend colour dot. |
| `.shai-risk-legend-row` | Legend row. |
| `.shai-risk-pill` | Risk class pill. |
| `.shai-section` | Landing section block. |
| `.shai-section-title` | Landing section heading. |
| `.shai-ritning` | The dimension drawing (`src/ui/ritning.py`). |
| `.shai-ritning-m` | Measurements on the drawing. Family only; the drawing writes its own size. |
| `.shai-ritning-narrow` | The phone variant of a drawing, laid out for 400 units. |
| `.shai-ritning-wide` | The desktop variant of a drawing, laid out for 860 units. |
| `.shai-ritning-s` | Ruler figures on the drawing. |
| `.shai-sidebar-brand` | Sidebar brand block. |
| `.shai-sidebar-footer` | Sidebar footer. |
| `.shai-sidebar-section-label` | Sidebar section label. |
| `.shai-stat-cell` | Stat strip cell. |
| `.shai-stat-label` | Stat caption. |
| `.shai-stat-strip` | Landing stat strip. |
| `.shai-stat-unit` | Stat unit. |
| `.shai-stat-value` | Stat figure. |
| `.shai-step` | Pipeline step card. |
| `.shai-step-arrow-svg` | Step connector arrow. |
| `.shai-step-connector` | Step connector slot. |
| `.shai-step-num` | Step number. |
| `.shai-step-text` | Step description. |
| `.shai-step-title` | Step title. |
| `.shai-steps` | Pipeline step row. |
| `.shai-swe-pin` | Ring marking the chosen municipality on the start-page map. |
| `.shai-swe` | The inline map of Sweden on the start page, 290 paths. |
| `.shai-table-scroll` | Scroll box around a table whose columns cannot shrink. |
| `.shai-table` | The one table style. Produced only by `data_table.py` (T3.8). |
| `.shai-vintage` | Data vintage badge (T3.6). |
| `.shai-vintage-dot` | Vintage badge status dot. |
| `.shai-weight-bar` | Index weight bar fill. |
| `.shai-weight-bar-wrap` | Weight bar track. |
| `.shai-weight-name` | Weight variable name. |
| `.shai-weight-pct` | Weight percentage. |
| `.shai-weight-row` | Weight row. |
| `.shai-year-display` | Selected-year figure. |
| `.shai-year-label` | Selected-year caption. |

**Naming.** One convention: everything this project defines starts `shai-`. Streamlit's
own DOM classes (`stApp`, `block-container`) are not ours to rename, and the
`variant-*`, `up`, `down`, `flat`, `lag`, `medel`, `hog` modifiers are only ever applied
alongside a `shai-` parent, never alone.

---

## 4. The map

**Folium**, not Plotly. `src/ui/choropleth.py` renders `data/geo/kommuner.geojson`.

**Basemap:** Esri `World_Light_Gray_Base`, with attribution and a background fallback.
CARTO was dropped in T1.6 because its tiles were not reliably reachable.

**Colour scale: empirical, not fixed.** The domain is built from the data each year.
It ends at the minimum and maximum, sits neutral at the median, and steps at the
quartiles. The previous fixed bounds of plus or minus 2.5 clipped 104
municipality-years off the green end while leaving the top 43 percent of the red ramp
unused, because `z_c` is left-skewed.

**Consequence for readers**, stated on the page itself: the scale is re-fitted every
year, so a colour means "among this year's most stretched", not a fixed price level.

> `folium_static` is deprecated upstream and scheduled for removal. See R8 in
> `docs/APP_REFERENCE.md` (Part II). Migrating to `st_folium` changes rerun behaviour and has not
> been done.

---

## 5. Charts

**Plotly**, everywhere except the map. `src/ui/chart_theme.py` owns the shared
visual language: `get_chart_layout` returns the font, the grid, the hover label and
the margins, and `CHART_PALETTE` holds the eight series colours. A figure builder
assembles traces and reference lines; it does not restate layout.

| Where | Builds |
|-------|--------|
| `src/kontantinsats/charts.py` | Regime comparison bars, reachability bars |
| `src/lan/charts.py` | The county trend chart, one colour per county |
| `src/scenario/charts.py` | The rate and inflation surface |
| Page scripts | Scenario bars, time series and the distribution histogram, inline |

**One diverging ramp.** `DIVERGING_SCALE` is the project's only diverging scale.
A chart that needs one uses it, reversed where the quantity runs the other way,
so a colour keeps its meaning across the site. The map spends it on a z-score
where low is good; the rate and inflation surface plots a change where high is
good and therefore reads the same ramp from the other end.

**Colours come from tokens.** `COLORS`, `CHART_PALETTE`, `DIVERGING_SCALE` and
`COUNTY_PALETTE`, never a literal. `COUNTY_PALETTE` holds one colour per county
for the Länsjämförelse trend chart: 21 generated hues, each darkened until it
clears 3:1 against the white card, which is where a 2px line stays legible.
`tests/test_chart_theme_guard.py` asserts that bound, so lightening one for
aesthetic reasons fails a test rather than a reader. `chart_theme.py` and `tokens.py` are where the hex values live;
everywhere else imports them. A literal paints the right pixel today and the
wrong one the day the palette moves.

**The toolbar setting is part of the language.** Every chart passes
`displayModeBar: "hover"`. Two charts on one site that disagree about whether a
toolbar appears read as a bug to the person using them.

**Numeric axes carry their unit.** Where two axes are in the same unit and the
relationship between them is the point, give them the same step and lock the
aspect with `scaleanchor`. The surface's 45 degree iso-lines are only true of the
picture because of that; before it, one axis moved 1 pp per cell and the other
2 pp, and the caption describing diagonals described arithmetic the render did
not show.

> **This section is enforced.** `tests/test_chart_theme_guard.py` builds every
> figure a test can build and asserts the layout came from `get_chart_layout` and
> that every colour is a token; it scans the source of every figure-building file
> for hex literals and built-in colorscale names, which a built figure cannot
> distinguish from tokens; and it scans call sites for `displayModeBar`. The
> three deviations this section used to record are fixed, and each one was
> re-introduced against the guard to confirm it fails. R14 in
> `docs/APP_REFERENCE.md` (Part II) is closed.

---

## 6. Components

| Component | Module | Notes |
|-----------|--------|-------|
| `page_title` | `components.py` | Header band with the year display |
| `kpi_card`, `render_kpi_row` | `components.py` | Omit `delta` when the metric cannot carry a trend (T1.9) |
| `card`, `card_header` | `components.py` | Generic container |
| `risk_pill` | `components.py` | Class pill. Orientation: `hog` is least affordable |
| `explanation` | `components.py` | Prose under a bare number |
| `help_badge` | `components.py` | Glossary popover. A real button, opens on focus |
| `vintage_badge` | `components.py` | Reads `generated_at()`, never the clock |
| `footer_note` | `components.py` | Source, vintage, version |
| `render_table` | `data_table.py` | The **only** producer of `.shai-table` |
| `by_risk`, `risk_codes` | `filters.py` | The **only** risk-label mapping |
| landing components | `landing.py` | Used by `app.py` alone |

---

## 7. Contributor checklist

Before opening a pull request that touches the interface:

- [ ] **New class?** Add it to section 3. `tests/test_design_system_doc.py` fails otherwise.
- [ ] **Removed a class?** Remove it from section 3 too, and check nothing still
      references it. `tests/test_css_naming.py` fails on a class used but not defined,
      and on one defined outside the `shai-` convention.
- [ ] **New user-facing string?** It goes in `SWEDISH_LABELS`, not inline.
- [ ] **String quotes a number?** Interpolate it from the artifact. A typed figure is
      Findings A, C and H returning. `tests/test_copy_matches_artifacts.py` is the guard.
- [ ] **New table?** Through `render_table`. No page builds table markup.
- [ ] **New chart?** Through `get_chart_layout`, with colours from `COLORS` or
      `DIVERGING_SCALE` and the same toolbar setting as its neighbours. Section 5
      says why; no test will catch you.
- [ ] **Filtering by risk?** Through `filters.py`. An empty selection means *all*.
- [ ] **Added a bare number to a page?** Add an `explanation()` beneath it.
- [ ] **File over 400 lines?** Split it, or justify the exemption in
      `tests/test_file_sizes.py` with a ceiling.
- [ ] `pytest tests/` passes, including the 81 page renders.

---

## 8. What this document does not cover

Visual equivalence with Skattekraftspanelen. D2 set convergence on that design as the
goal, and the components in section 6 were built from written task descriptions,
because the reference repository is not available on the
machine this work was done on. The capabilities are present and tested. **Whether they
look the same is unverified.** Re-check section 6 against the reference before treating
D2 as met.
