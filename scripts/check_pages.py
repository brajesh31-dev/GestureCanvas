"""Test the exact static artifact under /GestureCanvas/ or the deployed URL."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright, expect
from build_pages import build, ALLOWLIST
from check_web import check_touch

LIVE = "https://brajesh31-dev.github.io/GestureCanvas/"


def verify(browser, url, sha, artifact, width, height):
    context = browser.new_context(viewport={"width":width,"height":height},has_touch=True,
                                  reduced_motion="reduce",accept_downloads=True)
    page = context.new_page()
    requests, errors, unexpected, failures = [], [], [], []
    origin = urlsplit(url)
    def allowed_request(request_url):
        dest = urlsplit(request_url)
        path = dest.path.removeprefix(origin.path)
        allowed = (dest.scheme,dest.netloc)==(origin.scheme,origin.netloc) and dest.path.startswith(origin.path) and (path in ALLOWLIST or path=="")
        return allowed
    def route_request(route):
        if allowed_request(route.request.url):
            route.continue_()
        else:
            unexpected.append(route.request.url)
            route.abort()
    page.route("**/*",route_request)
    page.on("request",lambda req:requests.append(req.url))
    page.on("pageerror", lambda error:errors.append(str(error)))
    page.on("response", lambda response:failures.append((response.status,response.url)) if response.status>=400 else None)
    page.add_init_script("""window.cameraCalls=0;
    Object.defineProperty(navigator,'mediaDevices',{value:{getUserMedia:async()=>{
      window.cameraCalls++;throw Error('Camera access forbidden in public demo');
    },enumerateDevices:async()=>{window.cameraCalls++;throw Error('Device enumeration forbidden');}}});""")
    response = page.goto(url,wait_until="networkidle")
    assert response and response.ok, "Pages not reachable"
    expect(page.locator("#art")).to_be_visible()
    assert page.title()=="GestureCanvas — Camera-Free Drawing Studio"
    assert page.locator("video, #start, #stop, #model, input[type=file]").count()==0
    expect(page.locator("#status")).to_have_text("Ready. Camera-free demo.")
    metadata = context.request.get(url+"build-info.json",max_redirects=0)
    assert metadata.ok
    info = metadata.json()
    assert info == {"commit":sha,"scope":"camera-free"}, info
    for asset in sorted(ALLOWLIST):
        served = context.request.get(url+asset,max_redirects=0)
        assert served.ok, asset
        assert served.body() == (artifact / asset).read_bytes(), f"Served bytes differ: {asset}"
    assert b"CameraSession" not in (artifact / "studio.js").read_bytes()
    art=page.locator("#art")
    art.scroll_into_view_if_needed()
    b=art.bounding_box()
    x,y=b["x"]+b["width"]*.25,b["y"]+b["height"]*.25
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x+b["width"]*.2,y,steps=6)
    page.mouse.up()
    expect(page.locator("#count")).to_have_text("1 strokes")
    assert art.evaluate("(c)=>c.getContext('2d').getImageData(240,150,1,1).data[3]")>0
    page.locator("#undo").click()
    expect(page.locator("#count")).to_have_text("0 strokes")
    page.locator("#redo").click()
    expect(page.locator("#count")).to_have_text("1 strokes")
    check_touch(page,context,art)
    expect(page.locator("#count")).to_have_text("2 strokes")
    art.focus()
    page.keyboard.press("Space")
    page.keyboard.press("ArrowRight")
    page.keyboard.press("Space")
    expect(page.locator("#count")).to_have_text("3 strokes")
    page.locator("#simulate").click()
    page.locator("#pinch").click()
    art.scroll_into_view_if_needed()
    b=art.bounding_box()
    page.mouse.move(b["x"]+b["width"]*.4,b["y"]+b["height"]*.5)
    page.mouse.move(b["x"]+b["width"]*.6,b["y"]+b["height"]*.5,steps=5)
    page.locator("#pointer").click()
    expect(page.locator("#count")).to_have_text("4 strokes")
    with page.expect_download() as download:
        page.locator("#export").click()
    with TemporaryDirectory() as tmp:
        target=Path(tmp)/"art.png"
        download.value.save_as(target)
        data=target.read_bytes()
        assert data.startswith(b"\x89PNG\r\n\x1a\n")
        assert int.from_bytes(data[16:20],"big")==960
        assert int.from_bytes(data[20:24],"big")==600 and data[25]==6
    expect(page.locator("#status")).to_have_text("Artwork-only PNG exported.")
    page.locator("#clear").click()
    expect(page.locator("#no-clear")).to_be_focused()
    page.keyboard.press("Escape")
    expect(page.locator("#confirm")).to_be_hidden()
    expect(page.locator("#clear")).to_be_focused()
    expect(page.locator("#count")).to_have_text("4 strokes")
    page.locator("#clear").click()
    page.locator("#yes-clear").click()
    expect(page.locator("#count")).to_have_text("0 strokes")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert page.evaluate("window.cameraCalls")==0
    assert not unexpected, unexpected
    assert all(allowed_request(req) for req in requests), requests
    assert not failures, failures
    assert not errors, errors
    context.close()
    print(f"PASS Pages {width}x{height}: exact commit, subpath assets, pointer, touch, keyboard, simulation, history, RGBA export, no camera calls or unexpected requests")


def checks(url,sha,artifact):
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for width,height in [(1440,900),(390,844)]:
            verify(browser,url,sha,artifact,width,height)
        browser.close()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--live",action="store_true")
    parser.add_argument("--expected-sha")
    args=parser.parse_args()
    if args.live:
        if not args.expected_sha:
            parser.error("--live requires --expected-sha")
        with TemporaryDirectory() as tmp:
            artifact=Path(tmp)/"expected"
            sha=build(artifact)
            if sha!=args.expected_sha:
                parser.error("Check out the expected deployed commit before comparing artifact bytes")
            checks(LIVE,sha,artifact)
    else:
        with TemporaryDirectory() as tmp:
            artifact=Path(tmp)/"GestureCanvas"
            sha=build(artifact)
            server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=tmp))
            Thread(target=server.serve_forever,daemon=True).start()
            try:
                checks(f"http://127.0.0.1:{server.server_port}/GestureCanvas/",sha,artifact)
            finally:
                server.shutdown()
