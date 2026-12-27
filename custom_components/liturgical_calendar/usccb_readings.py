"""Extract reference labels only from the USCCB daily readings page."""
from html.parser import HTMLParser
import re


class _ReadingsParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_daily = False
        self.title = ""
        self.section = ""
        self.capture = None
        self.parts = []
        self.refs = {}
        self.ambiguous = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if self.capture:
            return
        if tag in ("h1", "h2", "h3") or (tag == "p" and
                "address" in attrs.get("class", "").split()):
            self.capture = tag
            self.parts = []

    def handle_data(self, data):
        if self.capture:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag != self.capture:
            return
        value = " ".join("".join(self.parts).split())
        self.capture = None
        if tag == "h1" and value == "Daily Readings":
            self.in_daily = True
        elif self.in_daily and tag == "h2" and not self.title:
            self.title = value
        elif self.title and tag == "h3":
            self.section = {
                "Reading 1": "first_reading", "Responsorial Psalm": "responsorial_psalm",
                "Reading 2": "second_reading", "Gospel": "gospel",
            }.get(value, "")
        elif self.title and tag == "p" and self.section and value:
            if self.section in self.refs or len(value) > 200:
                self.ambiguous = True
            else:
                self.refs[self.section] = value
            self.section = ""


def parse_usccb_page(html, day):
    """Return title and references only for the requested page date."""
    if not isinstance(html, str) or len(html) > 1_000_000:
        return None
    # The date in the current navigation item distinguishes the page from
    # adjacent days and from redirects to the latest readings.
    current = re.search(r'<li\b[^>]*class=["\'][^"\']*\bcurrent\b[^"\']*["\'][^>]*>\s*'
                        r'<time\b[^>]*datetime=["\']([^"\']+)["\']', html, re.I)
    if not current or current.group(1) != day:
        return None
    parser = _ReadingsParser()
    parser.feed(html)
    if parser.ambiguous or not parser.title or not all(
            key in parser.refs for key in ("first_reading", "gospel")):
        return None
    return parser.title, parser.refs
