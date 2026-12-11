"""Exercise the actual static browser studio without camera or remote dependencies."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import partial
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


def check(browser, width, height):
    context = browser.new_context(viewport={"width": width, "height": height}, accept_downloads=True)
    page = context.new_page()
    errors, external = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda req: external.append(req.url) if not req.url.startswith(("http://127.0.0.1:", "blob:", "data:")) else None)
    page.add_init_script("""Object.defineProperty(navigator, 'mediaDevices', {value: {
        getUserMedia: async () => { window.cameraCalls = (window.cameraCalls || 0) + 1; throw Error('unexpected camera request'); }
    }});""")
    page.goto(f"http://127.0.0.1:{PORT}/web/")
    art = page.locator("#art")
    expect(art).to_be_visible()
    expect(page.locator("#camera-state")).to_have_text("Camera off")
    page.locator("summary").click()
    page.locator("#start").click()
    expect(page.locator("#camera-state")).to_have_text("Choose a local model file first.")
    assert page.evaluate("window.cameraCalls || 0") == 0
    page.locator("summary").click()
    art.scroll_into_view_if_needed()
    b = art.bounding_box()
    x, y = b["x"] + b["width"]*.25, b["y"] + b["height"]*.25
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x+b["width"]*.2,y,steps=5)
    page.mouse.up()
    expect(page.locator("#count")).to_have_text("1 strokes")
    assert art.evaluate("(c) => c.getContext('2d').getImageData(240,150,1,1).data[3]") > 0
    page.locator("#undo").click()
    expect(page.locator("#count")).to_have_text("0 strokes")
    assert art.evaluate("(c) => c.getContext('2d').getImageData(240,150,1,1).data[3]") == 0
    page.locator("#redo").click()
    expect(page.locator("#count")).to_have_text("1 strokes")
    page.locator("#simulate").click()
    page.locator("#pinch").click()
    art.scroll_into_view_if_needed()
    b=art.bounding_box()
    page.mouse.move(b["x"]+b["width"]*.4,b["y"]+b["height"]*.5)
    page.mouse.move(b["x"]+b["width"]*.6,b["y"]+b["height"]*.5,steps=5)
    page.locator("#pointer").click()
    expect(page.locator("#count")).to_have_text("2 strokes")
    art.focus()
    page.keyboard.press("Space")
    page.keyboard.press("ArrowRight")
    page.keyboard.press("Space")
    expect(page.locator("#count")).to_have_text("3 strokes")
    page.locator("#clear").click()
    page.locator("#no-clear").click()
    expect(page.locator("#count")).to_have_text("3 strokes")
    with page.expect_download() as download:
        page.locator("#export").click()
    with TemporaryDirectory() as tmp:
        target=Path(tmp)/"art.png"
        download.value.save_as(target)
        assert target.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    page.locator("#clear").click()
    page.locator("#yes-clear").click()
    expect(page.locator("#count")).to_have_text("0 strokes")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.evaluate("window.cameraCalls || 0") == 0
    assert not errors, errors
    assert not external, external
    context.close()
    print(f"PASS Chromium {width}x{height}: pointer, simulation, keyboard, history, PNG, camera off, no external requests")


if __name__ == "__main__":
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
    PORT=server.server_port
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch()
            for width,height in [(1440,900),(390,844)]:
                check(browser,width,height)
            browser.close()
    finally:
        server.shutdown()
