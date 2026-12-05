"""Real browser smoke: page search, full reader, scans, navigation and graceful failure."""

import argparse
import json
import os
import shutil
import signal
import socket
import subprocess
import time
import urllib.request
from pathlib import Path

import yaml
from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    port = parser.parse_args().port
    root = Path.cwd()
    base = f"http://127.0.0.1:{port}"
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.2):
            raise RuntimeError(f"Port {port} occupied; do not stop another server")
    except ConnectionRefusedError:
        pass
    uv = shutil.which("uv") or str(root / ".cache/tools/bin/uv")
    command = [uv, "run", "tunisian-archives", "serve", "--host", "127.0.0.1", "--port", str(port)]
    artifacts = root / ".cache/reader-smoke"
    artifacts.mkdir(parents=True, exist_ok=True)
    results = {"port": port}
    with (artifacts / "server.log").open("w") as log:
        server = subprocess.Popen(
            command, stdout=log, stderr=subprocess.STDOUT, start_new_session=True
        )
        try:
            deadline = time.monotonic() + 30
            while True:
                if server.poll() is not None:
                    raise RuntimeError("Server exited; inspect smoke log")
                try:
                    with urllib.request.urlopen(base + "/health", timeout=1) as response:
                        results["health"] = json.load(response)
                    break
                except OSError:
                    if time.monotonic() > deadline:
                        raise RuntimeError("Server startup timed out") from None
                    time.sleep(0.1)
            with sync_playwright() as playwright:
                candidates = list(
                    (Path.home() / ".cache/ms-playwright").glob(
                        "chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
                    )
                )
                options = {"headless": True, "args": ["--no-sandbox"]}
                if candidates:
                    options["executable_path"] = str(sorted(candidates)[-1])
                browser = playwright.chromium.launch(**options)
                page = browser.new_page(viewport={"width": 1280, "height": 900})
                # No external source downloads: all expected scans are cached. Abort any
                # accidental external request, including the deliberate fallback test.
                page.route("https://gallica.bnf.fr/**", lambda route: route.abort())
                page.goto(base)
                assert page.get_by_role("heading", name="Tunisian Archives Explorer").count() == 1
                page.locator("#query").fill("impôts")
                page.get_by_role("button", name="Search", exact=True).click()
                first = page.locator("article.result").evaluate_all(
                    '(cards)=>cards.map(c=>c.dataset.ark+"/"+c.dataset.physicalPage)'
                )
                assert len(first) == 10 and len(set(first)) == 10
                assert page.locator("mark").count() > 0
                page.screenshot(path=str(artifacts / "search.png"), full_page=True)
                page.locator('nav[aria-label="Result pagination"] a[rel="next"]').click()
                second = page.locator("article.result").evaluate_all(
                    '(cards)=>cards.map(c=>c.dataset.ark+"/"+c.dataset.physicalPage)'
                )
                assert not set(first) & set(second)
                results["pagination_unique_pages"] = True
                page.locator("#query").fill("Tunisie")
                page.locator("#document-filter").select_option("bpt6k6209312q")
                page.get_by_role("button", name="Search", exact=True).click()
                assert page.locator("article.result").count() > 0
                assert all(
                    ark == "bpt6k6209312q"
                    for ark in page.locator("article.result").evaluate_all(
                        "(cards)=>cards.map(c=>c.dataset.ark)"
                    )
                )
                results["document_filter"] = True
                page.get_by_role("link", name="Read this page", exact=True).first.click()
                number = int(page.url.split("/pages/")[1].split("?")[0])
                manifest = yaml.safe_load((root / "data/corpus_manifest.yaml").read_text())
                entry = next(
                    k
                    for k, v in manifest["outputs"].items()
                    if v["sha256"] == manifest["retrieval_view_sha256"]
                )
                records = [
                    json.loads(line)
                    for line in (Path(manifest["bundle"]) / entry).read_text().splitlines()
                ]
                canonical = next(
                    p["index_text"]
                    for p in records
                    if p["document_ark"] == "bpt6k6209312q" and p["physical_page"] == number
                )
                assert page.locator(".transcription").inner_text() == canonical
                page.locator(".page-scan").wait_for(state="visible")
                page.wait_for_function('document.querySelector(".page-scan").naturalWidth > 0')
                assert page.locator("mark").count() > 0
                results["canonical_full_transcription"] = True
                results["cached_scan_display"] = True
                page.screenshot(path=str(artifacts / "reader.png"), full_page=True)
                page.get_by_role("link", name="Transcription only", exact=True).click()
                assert page.locator(".page-scan").count() == 0
                page.get_by_role("link", name="Scan only", exact=True).click()
                assert page.locator(".transcription").count() == 0
                page.get_by_role("link", name="Side-by-side", exact=True).click()
                page.locator('nav[aria-label="Physical page navigation"] a[rel="next"]').click()
                assert int(page.url.split("/pages/")[1].split("?")[0]) == number + 1
                assert "q=Tunisie" in page.url
                results["physical_navigation_and_query_state"] = True
                page.get_by_role("link", name="← Back to search results", exact=True).click()
                assert page.locator("#query").input_value() == "Tunisie"
                page.locator("aside .book a").first.click()
                assert page.get_by_role("link", name="Start reading", exact=True).count() == 1
                assert page.locator(".page-grid a").count() > 0
                page.screenshot(path=str(artifacts / "document.png"), full_page=True)
                results["document_view"] = True
                page.goto(base + "/documents/bpt6k112791m/pages/1")
                assert "Not indexed for retrieval" in page.locator(".exclusion").inner_text()
                assert (
                    page.get_by_role("link", name="Next physical page (2) →", exact=True).count()
                    == 1
                )
                results["excluded_page_browsable"] = True
                # Simulate unavailable image: the page and transcription must survive.
                page.route("**/documents/*/pages/*/scan", lambda route: route.abort())
                page.reload()
                page.locator("#scan-unavailable").wait_for(state="visible")
                assert page.locator(".transcription-panel").count() == 1
                results["graceful_scan_error"] = True
                mobile = browser.new_page(viewport={"width": 390, "height": 844})
                mobile.goto(base + "/documents/bpt6k112791m/pages/5")
                assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                results["mobile_layout"] = True
                browser.close()
        finally:
            if server.poll() is None:
                os.killpg(server.pid, signal.SIGINT)
                server.wait(timeout=10)
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.2):
            raise RuntimeError("Server still listening")
    except ConnectionRefusedError:
        pass
    results["server_stopped"] = True
    results["screenshots"] = str(artifacts)
    target = Path("reports/reader_browser_smoke_v2a1.json")
    target.write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
