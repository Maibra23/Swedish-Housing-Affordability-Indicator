"""Drive the running app the way a reader does, and fail on anything broken.

The suite renders pages and the screenshot harness photographs them, but
neither changes an input. This clicks through the controls that the blueprint
work touched: the year, the risk filter, and every input on Sida 04, checking
after each that no exception surfaced and that the drawing actually redrew.
"""

from __future__ import annotations

import re
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
READY = 90_000
SETTLE = 1200
failures: list[str] = []
checks = 0


def check(ok: bool, what: str) -> None:
    global checks
    checks += 1
    if not ok:
        failures.append(what)
    print(("  ok   " if ok else "  FAIL ") + what)


def serve() -> tuple[subprocess.Popen, str]:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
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
    raise SystemExit("streamlit did not start")


def settle(page) -> None:
    page.wait_for_selector('[data-testid="stApp"][data-test-script-state="notRunning"]', timeout=READY)
    page.wait_for_timeout(SETTLE)


def no_exception(page, where: str) -> None:
    check(not page.query_selector_all('[data-testid="stException"]'), f"{where}: no exception")


def drawing_signature(page) -> str | None:
    """The house's path data, which must change when the price changes."""
    el = page.query_selector(".shai-ritning svg path")
    return el.get_attribute("d") if el else None


def main() -> None:
    proc, base = serve()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1440, "height": 950})
            page.on("pageerror", lambda e: failures.append(f"page error: {e}"))

            print("\n-- every page loads --")
            for name, path in [
                ("Startsida", "/"), ("Riksöversikt", "/Riksoversikt"),
                ("Länsjämförelse", "/Lan_jamforelse"), ("Kommunanalys", "/Kommun_djupanalys"),
                ("Kontantinsats", "/Kontantinsats"), ("Scenario", "/Scenario"),
                ("Metodologi", "/Metodologi"),
            ]:
                page.goto(base + path, wait_until="networkidle", timeout=READY)
                settle(page)
                no_exception(page, name)
                check(page.query_selector(".shai-footer-note") is not None, f"{name}: rendered to the footer")

            print("\n-- Sida 04, the inputs that redraw the house --")
            page.goto(base + "/Kontantinsats", wait_until="networkidle", timeout=READY)
            settle(page)
            before = drawing_signature(page)
            check(before is not None, "the house is drawn")

            # Kommun: Stockholm -> Arjeplog. A different price means a different house.
            box = page.get_by_role("combobox").first
            box.click()
            page.wait_for_timeout(400)
            page.keyboard.type("Arjeplog")
            page.wait_for_timeout(600)
            page.keyboard.press("Enter")
            settle(page)
            no_exception(page, "after changing kommun")
            after = drawing_signature(page)
            check(after is not None and after != before, "the house redraws for a new kommun")
            check("Arjeplog" in page.inner_text('[data-testid="stMain"]'), "the page follows the new kommun")

            # Sparkvot: the slider moves the saving time, not the house.
            slider = page.query_selector('[data-testid="stSlider"] [role="slider"]')
            check(slider is not None, "the sparkvot slider is present")
            if slider:
                slider.click()
                for _ in range(5):
                    page.keyboard.press("ArrowRight")
                settle(page)
                no_exception(page, "after moving sparkvot")

            # Pristyp: Bostadsrätt moves the page to län level.
            br = page.get_by_text("Bostadsrätt", exact=True).first
            if br.count() if hasattr(br, "count") else True:
                br.click()
                settle(page)
                no_exception(page, "after switching to bostadsrätt")
                check(drawing_signature(page) is not None, "the house survives the pristyp switch")

            # Hushållstyp: two incomes.
            par = page.get_by_text("Par (2 inkomster)", exact=True).first
            par.click()
            settle(page)
            no_exception(page, "after switching to two incomes")

            print("\n-- the sparår ruler --")
            text = page.inner_text('[data-testid="stMain"]')
            check("år" in text, "the ruler's unit is on the page")
            bars = page.query_selector_all(".shai-ritning svg rect")
            check(len(bars) >= 2, f"the ruler drew its bars ({len(bars)} rects in drawings)")

            print("\n-- sidebar: year and risk filter --")
            page.goto(base + "/Riksoversikt", wait_until="networkidle", timeout=READY)
            settle(page)
            year = page.get_by_role("button", name="2019", exact=True).first
            year.click()
            settle(page)
            no_exception(page, "after changing the year to 2019")
            check("2019" in page.inner_text('[data-testid="stMain"]'), "the page follows the year")

            pill = page.get_by_role("button", name="Hög", exact=True).first
            pill.click()
            settle(page)
            no_exception(page, "after applying the risk filter")

            print("\n-- Scenario: a preset and a slider --")
            page.goto(base + "/Scenario", wait_until="networkidle", timeout=READY)
            settle(page)
            preset = page.get_by_role("button", name=re.compile("Räntecykeln")).first
            preset.click()
            settle(page)
            no_exception(page, "after applying a scenario preset")
            check("procentenheter" in page.inner_text('[data-testid="stMain"]'),
                  "the scenario reports a change")

            browser.close()
    finally:
        proc.terminate()
        proc.wait(timeout=20)

    print(f"\n{checks - len(failures)}/{checks} checks passed")
    if failures:
        print("FAILURES:")
        for f in failures:
            print("  -", f)
        raise SystemExit(1)
    print("the app works")


if __name__ == "__main__":
    main()
