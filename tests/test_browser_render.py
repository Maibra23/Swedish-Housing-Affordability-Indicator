"""What the browser shows, checked in the browser.

AppTest sees the Markdown a page sends, not what a browser makes of it. The
October 2026 audit found the footer printing ``<span>Data uppdaterad …</span>``
as literal text on six of seven pages while 1 303 tests passed, because a blank
line inside an HTML string is harmless to AppTest and fatal to the Markdown
renderer. This module starts the app, opens every page in Chromium at desktop
and phone width, and asserts on the rendered DOM.

Skipped when Playwright or its Chromium build is not installed, or when
``SHAI_SKIP_BROWSER=1``. About a minute and a half.
"""

from __future__ import annotations

import os
import re
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

if os.environ.get("SHAI_SKIP_BROWSER") == "1":
    pytest.skip("SHAI_SKIP_BROWSER=1", allow_module_level=True)
sync_api = pytest.importorskip("playwright.sync_api")

PAGES = {
    "start": "/",
    "rv": "/Riksoversikt",
    "lj": "/Lan_jamforelse",
    "kd": "/Kommun_djupanalys",
    "ki": "/Kontantinsats",
    "sc": "/Scenario",
    "mt": "/Metodologi",
    "jf": "/Jamfor_kommuner",
}
DESKTOP = {"width": 1440, "height": 900}
PHONE = {"width": 390, "height": 844}
#: Short pause after the page reports it has finished, for Plotly and Leaflet to
#: lay out. Readiness itself is waited for, not slept for: the suite used to
#: sleep a fixed 6 s per page load, 90 s of a three-minute module.
SETTLE_MS = 1500
READY_TIMEOUT_MS = 90_000

# Leaf elements whose text is wider than their box and cut off.
CLIPPED_JS = """
() => [...document.querySelectorAll('[data-testid="stMain"] *')]
  .filter(el => {
    if (el.children.length || !el.textContent.trim()) return false;
    const cs = getComputedStyle(el);
    const clips = cs.overflow === 'hidden' || cs.overflowX === 'hidden' || cs.textOverflow === 'ellipsis';
    return clips && el.scrollWidth > el.clientWidth + 2 && el.offsetParent !== null;
  })
  .map(el => el.textContent.trim().slice(0, 60))
"""

LITERAL_MARKUP_JS = """
() => [...document.querySelectorAll('[data-testid="stMain"] pre, [data-testid="stMain"] code')]
  .map(el => el.innerText).filter(t => /<\\/?(span|div|code|strong)\\b/.test(t))
"""


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(scope="module")
def base_url():
    port = _free_port()
    proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless", "true",
         "--server.port", str(port), "--browser.gatherUsageStats", "false"],
        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen(url + "/_stcore/health", timeout=1)
                break
            except OSError:
                time.sleep(1)
        else:
            pytest.fail("streamlit did not start within 60 s")
        yield url
    finally:
        proc.terminate()
        proc.wait(timeout=20)


@pytest.fixture(scope="module")
def browser():
    with sync_api.sync_playwright() as p:
        try:
            chromium = p.chromium.launch()
        except Exception as exc:  # noqa: BLE001 - a missing browser build is a skip, not a failure
            pytest.skip(f"Chromium not available: {exc}")
        yield chromium
        chromium.close()


def _sidebar_open(sidebar) -> bool:
    """Whether the sidebar is expanded, on Streamlit before and after 1.68.

    Older releases set `aria-expanded`; 1.68 replaced it with `data-collapsed`.
    """
    if sidebar is None:
        return False
    if sidebar.get_attribute("aria-expanded") is not None:
        return sidebar.get_attribute("aria-expanded") == "true"
    return sidebar.get_attribute("data-collapsed") == "false"


def _open(browser, base_url: str, path: str, viewport: dict):
    page = browser.new_page(viewport=viewport)
    page.goto(base_url + path, wait_until="networkidle", timeout=READY_TIMEOUT_MS)
    # The script has run to the end, and the footer, which every page draws
    # last, is in the DOM.
    page.wait_for_selector(
        '[data-testid="stApp"][data-test-script-state="notRunning"]', timeout=READY_TIMEOUT_MS
    )
    page.wait_for_selector(".shai-footer-note", state="attached", timeout=READY_TIMEOUT_MS)
    page.wait_for_timeout(SETTLE_MS)
    return page


@pytest.mark.parametrize("key", PAGES)
def test_desktop_page_renders_clean(browser, base_url: str, key: str) -> None:
    page = _open(browser, base_url, PAGES[key], DESKTOP)
    try:
        assert not page.query_selector_all('[data-testid="stException"]'), "page raised"
        assert page.evaluate(LITERAL_MARKUP_JS) == [], "HTML is shown as text (A-01)"
        assert page.evaluate(CLIPPED_JS) == [], "text clipped by its container (A-21)"
        footer = page.inner_text(".shai-footer-note")
        assert "Data uppdaterad" in footer and "<span" not in footer
    finally:
        page.close()


@pytest.mark.parametrize("key", PAGES)
def test_phone_page_opens_on_content(browser, base_url: str, key: str) -> None:
    page = _open(browser, base_url, PAGES[key], PHONE)
    try:
        width = page.evaluate("() => document.documentElement.scrollWidth")
        assert width <= PHONE["width"] + 2, f"page scrolls sideways ({width}px)"
        sidebar = page.query_selector('[data-testid="stSidebar"]')
        assert not _sidebar_open(sidebar), "sidebar covers the page on first load (A-08)"
    finally:
        page.close()


def test_phone_can_open_the_sidebar(browser, base_url: str) -> None:
    """With the sidebar collapsed on phones, its reopen button must be reachable.

    The button lives in Streamlit's header, which the app hides. Opening on the
    content (A-08) is only safe if a visitor can still reach the navigation and
    the year selector.
    """
    page = _open(browser, base_url, PAGES["rv"], PHONE)
    try:
        toggle = page.query_selector('[data-testid="stExpandSidebarButton"]')
        assert toggle is not None and toggle.is_visible(), "no visible way to open the sidebar"
        toggle.click()
        page.wait_for_timeout(1500)
        sidebar = page.query_selector('[data-testid="stSidebar"]')
        assert _sidebar_open(sidebar)
        assert page.is_visible("text=Kontantinsatsanalys")
    finally:
        page.close()


#: Every navigation label, with how much room its box gives it.
NAV_WIDTHS_JS = """
() => [...document.querySelectorAll(
    '[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] span'
)].map(el => ({text: el.innerText.trim(), needs: el.scrollWidth, has: el.clientWidth}))
"""


def test_no_navigation_label_is_clipped(browser, base_url: str) -> None:
    """The sidebar is a fixed width, so every page name has a fixed budget.

    `test_desktop_page_renders_clean` measures clipping inside `stMain` only,
    which left the navigation unguarded: moving to Work Sans, a wider face than
    the one the labels were written against, pushed "Metodologi och källor" to
    169px of a 160px box and it rendered as "Metodologi och källc". Streamlit
    clips a page link with an ellipsis rather than wrapping it, so nothing
    overflowed and nothing failed. This measures the labels themselves.
    """
    page = _open(browser, base_url, PAGES["start"], DESKTOP)
    try:
        labels = page.evaluate(NAV_WIDTHS_JS)
        assert labels, "no navigation labels found, so nothing was checked"
        clipped = [f"{row['text']!r} needs {row['needs']}px, has {row['has']}px"
                   for row in labels if row["needs"] > row["has"]]
        assert not clipped, f"navigation labels cut off: {clipped}"
    finally:
        page.close()


#: How far the main column can be scrolled sideways, and what sticks out.
#:
#: `documentElement.scrollWidth` is the wrong thing to measure. Streamlit gives
#: `stMain` its own `overflow-x: auto`, so content wider than the phone scrolls
#: *that* rather than the document: the document check stays at 390 and passes
#: while the reader is dragging the entire page left and right to read a table.
#: Four Markdown tables on Metodologi, up to 692 px, did exactly that.
SIDEWAYS_JS = """
() => {
  const main = document.querySelector('[data-testid="stMain"]');
  if (!main) return {missing: true};
  const over = [];
  main.querySelectorAll('table, svg, pre, img').forEach(el => {
    const w = el.getBoundingClientRect().width;
    if (w <= main.clientWidth + 1) return;
    // Something between it and stMain must take the scrolling instead.
    for (let p = el.parentElement; p && p !== main; p = p.parentElement) {
      const x = getComputedStyle(p).overflowX;
      if (x === 'auto' || x === 'scroll') return;
    }
    const name = String(el.className.baseVal ?? el.className).trim().slice(0, 30);
    over.push(el.tagName.toLowerCase() + (name ? '.' + name : '') + ' ' + Math.round(w) + 'px');
  });
  return {scrollWidth: main.scrollWidth, clientWidth: main.clientWidth, over};
}
"""


@pytest.mark.parametrize("key", PAGES)
def test_only_the_wide_thing_scrolls_not_the_page(browser, base_url: str, key: str) -> None:
    """At phone width the page must not scroll sideways; wide content scrolls itself.

    Both halves matter and neither implies the other. A table can be reachable
    and still be wrong, if reaching it means dragging the whole column; and a
    page can sit still while its widest table is quietly cut off. So this
    asserts that `stMain` has nothing to scroll, and names anything too wide
    that has no scrolling parent of its own to do it instead.
    """
    page = _open(browser, base_url, PAGES[key], PHONE)
    try:
        r = page.evaluate(SIDEWAYS_JS)
        assert not r.get("missing"), "no main container"
        assert not r["over"], (
            f"/{key}: too wide for the phone with nothing to scroll it: {r['over']}"
        )
        assert r["scrollWidth"] <= r["clientWidth"] + 1, (
            f"/{key}: the page scrolls sideways, "
            f"{r['scrollWidth']}px of content in {r['clientWidth']}px"
        )
    finally:
        page.close()


#: Every heading in the main area, in document order, as a screen reader meets
#: it: an `h1`-`h6` element, or anything carrying `role="heading"`.
#:
#: Both forms have to count. The page and card titles are divs with
#: `role="heading"` and an `aria-level`, not `h1` and `h2` elements, because
#: Streamlit's Markdown renderer claims real heading tags: it rewrites them
#: with generated anchor ids and wrapper spans. On a card whose title carries a
#: glossary badge it built the id from the badge's hidden definitions too, and
#: the extra markup moved the layout. The accessibility tree is identical
#: either way, which is what this is really about.
HEADINGS_JS = """
() => [...document.querySelectorAll(
    '[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3, '
    + '[data-testid="stMain"] h4, [data-testid="stMain"] h5, [data-testid="stMain"] h6, '
    + '[data-testid="stMain"] [role="heading"]')]
  .map(el => ({
    level: el.hasAttribute('aria-level')
      ? Number(el.getAttribute('aria-level'))
      : Number(el.tagName[1]),
    text: el.innerText.trim().slice(0, 50),
  }))
"""


@pytest.mark.parametrize("key", PAGES)
def test_page_has_exactly_one_h1(browser, base_url: str, key: str) -> None:
    """One level-one heading names the page; a reader jumping by heading starts there.

    The page and card titles were plain divs until this release. They looked
    like headings and carried none of the meaning, so every page but the start
    page offered a screen reader no outline at all: six of the seven had no
    level-one heading.
    """
    page = _open(browser, base_url, PAGES[key], DESKTOP)
    try:
        tops = [h["text"] for h in page.evaluate(HEADINGS_JS) if h["level"] == 1]
        assert len(tops) == 1, f"/{key}: expected one level-1 heading, found {len(tops)}: {tops}"
    finally:
        page.close()


@pytest.mark.parametrize("key", PAGES)
def test_heading_levels_are_not_skipped(browser, base_url: str, key: str) -> None:
    """An outline with a hole in it is as hard to navigate as no outline.

    Jumping from level 1 to level 3 tells a screen reader there is a level it
    failed to find. Going back up any distance is fine: a level 2 after a
    level 3 is the next section, not a gap.
    """
    page = _open(browser, base_url, PAGES[key], DESKTOP)
    try:
        heads = page.evaluate(HEADINGS_JS)
        assert heads, f"/{key}: no headings at all"
        skips = [
            f"level {a['level']} {a['text']!r} -> level {b['level']} {b['text']!r}"
            for a, b in zip(heads, heads[1:])
            if b["level"] > a["level"] + 1
        ]
        assert not skips, f"/{key}: heading levels skipped: {skips}"
    finally:
        page.close()


@pytest.mark.parametrize("key", PAGES)
def test_the_accessibility_tree_really_sees_the_headings(browser, base_url: str, key: str) -> None:
    """Assert on the tree the browser exposes, not on the markup we wrote.

    `role="heading"` is only worth anything if it survives into the
    accessibility tree, and a test that reads our own attributes back would
    pass whether it did or not. Playwright renders that tree as an ARIA
    snapshot, in which a heading appears as `- heading "text" [level=1]`.
    """
    page = _open(browser, base_url, PAGES[key], DESKTOP)
    try:
        snapshot = page.locator('[data-testid="stMain"]').aria_snapshot()
        levels = [int(m) for m in re.findall(r"- heading .*?\[level=(\d+)\]", snapshot)]
        assert levels, f"/{key}: the accessibility tree exposes no headings"
        assert levels.count(1) == 1, (
            f"/{key}: expected one level-1 heading in the accessibility tree, "
            f"found {levels.count(1)} (levels seen: {sorted(set(levels))})"
        )
    finally:
        page.close()
