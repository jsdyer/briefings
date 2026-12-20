"""Check the local register, note reader and browser-only drafts in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import threading

from playwright.sync_api import expect, sync_playwright


class StaticSite(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(page, base):
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.route("https://**/*", lambda route: route.fulfill(body=""))
    page.route("**/assets/tool-metrics.js", lambda route: route.fulfill(body=""))
    page.goto(base, wait_until="domcontentloaded")
    q = page.locator
    q(".result").first.wait_for(timeout=60_000)
    expect(q("#query")).to_be_visible()
    q("#search-options summary").click()
    q("#sort").select_option("oldest")
    expect(q("#status")).to_contain_text("oldest first")
    q("#search-options summary").click()
    q("#applied button").click()
    expect(q("#status")).to_contain_text("newest first")
    expect(q("#applied")).to_be_hidden()
    q("#jump-results").click()
    q(".result-actions").first.locator("button").first.click()
    expect(q("#record")).to_be_visible()
    expect(q("#back-note")).to_be_disabled()
    first_title = q("#detail-title").inner_text()
    q("#draft-text").fill("Locally edited draft")
    q("#save-detail").click()
    expect(q("#saved-count")).to_have_text("1")
    assert "Locally edited draft" not in page.evaluate("localStorage.getItem('briefings.saved.v1')")
    q("#forward-note").click()
    expect(q("#position")).to_contain_text("2 /")
    assert "Locally edited draft" not in q("#draft-text").input_value()
    q("#back-note").click()
    expect(q("#draft-text")).to_have_value("Locally edited draft")
    for width in [320, 390, 768, 1280]:
        page.set_viewport_size({"width": width, "height": 820})
        assert q("#record").evaluate("d => d.scrollWidth <= d.clientWidth+1")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.keyboard.press("Escape")
    q("#query").fill("doesnotexist73286915")
    expect(q("#empty")).to_contain_text("No matching notes")
    page.set_viewport_size({"width":390,"height":844})
    q("#jump-saved").click()
    q(".saved-view").click()
    expect(q("#turn")).to_be_hidden()
    expect(q("#detail-title")).to_have_text(first_title)
    expect(q("#draft-text")).to_have_value("Locally edited draft")
    page.keyboard.press("Escape")
    q("#make-batch").click()
    assert "Access to Information Act" in q("#batch-text").input_value()
    q("#saved-list button").last.click()
    expect(q("#batch-status")).to_contain_text("selection changed")
    expect(q("#saved-count")).to_have_text("0")
    expect(q("#make-batch")).to_be_disabled()
    expect(q("#results")).to_be_empty()
    assert not errors, errors


def main():
    site = Path(__file__).resolve().parents[1] / "dist"
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(StaticSite, directory=str(site)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            page = browser.new_page(viewport={"width": 390, "height": 844})
            check(page, f"http://127.0.0.1:{server.server_port}/")
            browser.close()
            print("Passed briefing note filters, reader, saved records and draft isolation")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
