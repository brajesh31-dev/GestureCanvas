"""Exercise the actual static browser studio without camera or remote dependencies."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import partial
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


def check_focus(page):
    page.keyboard.press("Tab")
    expect(page.locator(".skip")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("#art")).to_be_focused()
    assert page.locator("#art").evaluate("(e) => getComputedStyle(e).outlineStyle === 'solid'")
    for selector in ["#pointer","#simulate","summary",'[data-color="white"]','[data-color="black"]','[data-color="teal"]','[data-color="blue"]','[data-color="rose"]','[data-color="yellow"]','[data-color="purple"]',"#size","#erase","#clear","#export","footer a"]:
        page.keyboard.press("Tab")
        node=page.locator(selector)
        expect(node).to_be_focused()
        assert node.evaluate("(e) => getComputedStyle(e).outlineStyle === 'solid' && parseFloat(getComputedStyle(e).outlineWidth) >= 2"), selector
    page.locator('[data-color="teal"]').focus()
    assert page.locator('[data-color="teal"]').evaluate("(e) => e.getBoundingClientRect().width >= 44 && e.getBoundingClientRect().height >= 44")


def check_touch(page, context, art):
    art.scroll_into_view_if_needed()
    b=art.bounding_box()
    x,y=b["x"]+b["width"]*.15,b["y"]+b["height"]*.8
    cdp=context.new_cdp_session(page)
    try:
        cdp.send("Input.dispatchTouchEvent",{"type":"touchStart","touchPoints":[{"x":x,"y":y}]})
        cdp.send("Input.dispatchTouchEvent",{"type":"touchMove","touchPoints":[{"x":x+b["width"]*.2,"y":y}]})
        cdp.send("Input.dispatchTouchEvent",{"type":"touchEnd","touchPoints":[]})
        assert art.evaluate("(c) => c.getContext('2d').getImageData(144,480,1,1).data[3]")>0
    finally:
        cdp.detach()


def check(browser, width, height):
    context = browser.new_context(viewport={"width": width, "height": height}, accept_downloads=True, has_touch=True, reduced_motion="reduce")
    page = context.new_page()
    errors, external, runtime_requests = [], [], []
    page.on("request", lambda req: runtime_requests.append(req.url) if "/vendor/" in req.url or req.url.endswith(".task") else None)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda req: external.append(req.url) if not req.url.startswith(("http://127.0.0.1:", "blob:", "data:")) else None)
    page.add_init_script("""Object.defineProperty(navigator, 'mediaDevices', {value: {
        getUserMedia: async () => { window.cameraCalls = (window.cameraCalls || 0) + 1; throw Error('unexpected camera request'); }
    }});""")
    page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(f"http://127.0.0.1:{PORT}/") else route.abort())
    page.goto(f"http://127.0.0.1:{PORT}/web/")
    art = page.locator("#art")
    expect(art).to_be_visible()
    assert page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
    assert art.evaluate("(c) => getComputedStyle(c).animationName === 'none' && getComputedStyle(c).transitionDuration === '0s'")
    check_focus(page)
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
    page.locator("#undo").focus()
    page.keyboard.press("Enter")
    expect(page.locator("#redo")).to_be_focused()
    expect(page.locator("#status")).to_have_text("Undid stroke.")
    expect(page.locator("#count")).to_have_text("0 strokes")
    assert art.evaluate("(c) => c.getContext('2d').getImageData(240,150,1,1).data[3]") == 0
    page.keyboard.press("Enter")
    expect(page.locator("#undo")).to_be_focused()
    expect(page.locator("#status")).to_have_text("Restored stroke.")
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
    expect(page.locator("#status")).to_have_text("Keyboard stroke ended.")
    page.locator("#clear").click()
    expect(page.locator("#no-clear")).to_be_focused()
    expect(page.locator("#status")).to_have_text("Clear artwork? Confirm or cancel.")
    page.keyboard.press("Escape")
    expect(page.locator("#clear")).to_be_focused()
    expect(page.locator("#status")).to_have_text("Clear cancelled.")
    expect(page.locator("#count")).to_have_text("3 strokes")
    check_touch(page, context, art)
    expect(page.locator("#count")).to_have_text("4 strokes")
    # A brush change announces selection and keeps a distinguishable pressed state.
    page.locator('[data-color="black"]').click()
    expect(page.locator("#status")).to_have_text("black brush selected.")
    expect(page.locator('[data-color="black"]')).to_have_attribute("aria-pressed","true")
    page.locator("#erase").click()
    expect(page.locator("#status")).to_have_text("Eraser selected.")
    expect(page.locator("#erase")).to_have_attribute("aria-pressed","true")
    assert page.locator("#status").get_attribute("role") == "status"
    assert page.locator("#status").get_attribute("aria-live") == "polite"
    with page.expect_download() as download:
        page.locator("#export").click()
    with TemporaryDirectory() as tmp:
        target=Path(tmp)/"art.png"
        download.value.save_as(target)
        data=target.read_bytes()
        assert data.startswith(b"\x89PNG\r\n\x1a\n")
        assert int.from_bytes(data[16:20],"big")==960 and int.from_bytes(data[20:24],"big")==600
        assert data[25]==6  # RGBA PNG, not a screenshot
    expect(page.locator("#status")).to_have_text("Artwork-only PNG exported.")
    page.locator("#clear").click()
    page.locator("#yes-clear").click()
    expect(page.locator("#count")).to_have_text("0 strokes")
    expect(page.locator("#clear")).to_be_focused()
    expect(page.locator("#status")).to_have_text("Artwork and history cleared.")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.evaluate("window.cameraCalls || 0") == 0
    result=page.evaluate("async () => { const {checkCamera}=await import('/scripts/camera_mock.mjs'); return await checkCamera(); }")
    assert len(result)==8, result
    print("PASS mock camera lifecycle: "+", ".join(result))
    assert not errors, errors
    assert not external, external
    assert not runtime_requests, runtime_requests
    context.close()
    print(f"PASS Chromium {width}x{height}: pointer, touch, simulation, keyboard, focus, status, reduced motion, history, PNG, camera off, no external requests")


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
