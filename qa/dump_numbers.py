"""Every number the app renders, per page, as a stable text file.

Used to prove a visual change moved no values: run it on both revisions and
diff. Numbers only, because the copy and the markup are expected to differ.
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
NUMBER = re.compile(r"[−-]?\d[\d  ]*(?:,\d+)?\s*(?:%|SEK|tkr|år|×|pp)?")


def main(out_path: str) -> None:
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
            break
        except OSError:
            time.sleep(1)
    lines: list[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for name, path in PAGES.items():
                page = browser.new_page(viewport={"width": 1440, "height": 950})
                page.goto(url + path, wait_until="networkidle", timeout=90_000)
                page.wait_for_selector(
                    '[data-testid="stApp"][data-test-script-state="notRunning"]', timeout=90_000
                )
                page.wait_for_selector(".shai-footer-note", state="attached", timeout=90_000)
                page.wait_for_timeout(2500)
                text = page.inner_text('[data-testid="stMain"]')
                found = [m.group(0).strip() for m in NUMBER.finditer(text)]
                # Normalise the minus so a typography change is not read as a
                # value change, and drop bare separators.
                found = [f.replace("−", "-").replace(" ", " ") for f in found]
                found = [f for f in found if any(c.isdigit() for c in f)]
                lines.append(f"### {name}  ({len(found)} numbers)")
                lines += sorted(found)
                page.close()
            browser.close()
    finally:
        proc.terminate()
        proc.wait(timeout=20)
    Path(out_path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out_path}: {len(lines)} lines")


if __name__ == "__main__":
    main(sys.argv[1])
