"""Full-page screenshots of every page, at desktop and phone width.

    python qa/screenshots.py before
    python qa/screenshots.py after

Writes `qa/out/<label>/<page>_<width>.png` and `qa/out/<label>/console.txt`.
The output directory is ignored by git: these are release QA pairs, looked at
once and regenerated on demand, not artifacts the repository carries.

Readiness is the same contract `tests/test_browser_render.py` uses, so a
screenshot shows what that suite asserts on: the script state is `notRunning`,
the footer every page draws last is attached, and Plotly and Leaflet have had
`SETTLE_MS` to lay out. Waiting for `networkidle` alone photographs a half-drawn
map.

`full_page=True` is not enough on its own. Streamlit scrolls inside
`[data-testid="stMain"]`, not on the document, so the page Playwright measures
is exactly one viewport tall and the screenshot stops at the fold. The viewport
is therefore grown to the container's own scroll height and the page given a
moment to re-lay-out before the shot, which is also what makes the phone-width
images show more than the header.
"""

from __future__ import annotations

import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

PAGES = {
    "00_start": "/",
    "01_riksoversikt": "/Riksoversikt",
    "02_lan_jamforelse": "/Lan_jamforelse",
    "03_kommun_djupanalys": "/Kommun_djupanalys",
    "04_kontantinsats": "/Kontantinsats",
    "05_scenario": "/Scenario",
    "06_metodologi": "/Metodologi",
    "07_jamfor_kommuner": "/Jamfor_kommuner",
}
VIEWPORTS = {"1440x900": {"width": 1440, "height": 900}, "390x844": {"width": 390, "height": 844}}
SETTLE_MS = 2500
READY_TIMEOUT_MS = 90_000
#: Chromium refuses a screenshot past roughly 16 384 px, and nothing readable
#: lives below that anyway.
MAX_HEIGHT = 16_000

#: The scrolling element is Streamlit's main container, not the document.
SCROLL_HEIGHT_JS = """
() => {
  const main = document.querySelector('[data-testid="stMain"]');
  return main ? main.scrollHeight : document.body.scrollHeight;
}
"""


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _serve() -> tuple[subprocess.Popen, str]:
    port = _free_port()
    proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless", "true",
         "--server.port", str(port), "--browser.gatherUsageStats", "false"],
        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    url = f"http://127.0.0.1:{port}"
    for _ in range(60):
        try:
            urllib.request.urlopen(url + "/_stcore/health", timeout=1)
            return proc, url
        except OSError:
            time.sleep(1)
    proc.terminate()
    raise SystemExit("streamlit did not start within 60 s")


def main(label: str) -> None:
    out = ROOT / "qa" / "out" / label
    out.mkdir(parents=True, exist_ok=True)
    console: list[str] = []
    proc, base = _serve()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for size, viewport in VIEWPORTS.items():
                for name, path in PAGES.items():
                    page = browser.new_page(viewport=viewport)
                    page.on("console", lambda m, n=name, s=size:
                            console.append(f"{n} {s} [{m.type}] {m.text}")
                            if m.type in ("error", "warning") else None)
                    page.on("pageerror", lambda e, n=name, s=size:
                            console.append(f"{n} {s} [pageerror] {e}"))
                    page.goto(base + path, wait_until="networkidle", timeout=READY_TIMEOUT_MS)
                    page.wait_for_selector(
                        '[data-testid="stApp"][data-test-script-state="notRunning"]',
                        timeout=READY_TIMEOUT_MS,
                    )
                    page.wait_for_selector(".shai-footer-note", state="attached",
                                           timeout=READY_TIMEOUT_MS)
                    page.wait_for_timeout(SETTLE_MS)
                    full = page.evaluate(SCROLL_HEIGHT_JS)
                    height = max(viewport["height"], min(int(full) + 40, MAX_HEIGHT))
                    if height > viewport["height"]:
                        page.set_viewport_size({"width": viewport["width"], "height": height})
                        page.wait_for_timeout(SETTLE_MS)
                    page.screenshot(path=str(out / f"{name}_{size}.png"), full_page=True)
                    print(f"  {name} {size}")
                    page.close()
            browser.close()
    finally:
        proc.terminate()
        proc.wait(timeout=20)
    (out / "console.txt").write_text(
        "\n".join(console) or "no errors or warnings\n", encoding="utf-8"
    )
    print(f"{len(PAGES) * len(VIEWPORTS)} screenshots in {out}")
    print(f"console: {len(console)} error or warning lines")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "before")
