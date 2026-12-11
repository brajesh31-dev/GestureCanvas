"""Validate camera-free SEO template and staged-site metadata without network."""
from html.parser import HTMLParser
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
URL = "https://brajesh31-dev.github.io/GestureCanvas/"
DESCRIPTION = "Camera-free browser drawing studio with pointer, touch, keyboard, simulated pinch, undo/redo, and transparent PNG export."


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self.links = {}
        self.tags = set()
        self.title = ""
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.add(tag)
        if tag == "meta":
            key = a.get("name") or a.get("property")
            if key:
                assert key not in self.meta, key
                self.meta[key] = a.get("content")
        if tag == "link":
            self.links[a.get("rel")] = a.get("href")
        if tag == "title":
            self.in_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def check(directory):
    parser = Metadata()
    parser.feed((directory / "index.html").read_text(encoding="utf-8"))
    assert parser.title == "GestureCanvas — Camera-Free Drawing Studio"
    assert parser.meta["description"] == DESCRIPTION
    assert parser.meta["author"] == "Brajesh Kumar"
    assert parser.meta["robots"] == "index,follow"
    assert parser.meta["og:url"] == parser.links["canonical"] == URL
    assert parser.meta["og:description"] == parser.meta["twitter:description"] == DESCRIPTION
    assert parser.links["icon"] == "assets/logo.svg"
    assert parser.links["stylesheet"] == "studio.css"
    assert "video" not in parser.tags
    root = ET.parse(directory / "sitemap.xml").getroot()
    ns = {"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
    assert [e.text for e in root.findall("s:url/s:loc",ns)] == [URL]
    assert f"Sitemap: {URL}sitemap.xml" in (directory / "robots.txt").read_text()
    print("PASS SEO metadata, project canonical, relative asset paths, sitemap")


if __name__ == "__main__":
    check(ROOT / "pages")
