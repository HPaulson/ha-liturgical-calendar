"""Render documentation images from the actual cards and offline calendar fixtures.

Install Playwright and Chromium first. No Home Assistant credentials are used.
"""
import argparse
import gzip
import importlib
import json
from pathlib import Path
import sys
import threading
import types
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components/liturgical_calendar"
OUTPUT = ROOT / "docs/screenshots"
package = types.ModuleType("litcal_docs")
package.__path__ = [str(COMPONENT)]
sys.modules[package.__name__] = package
api = importlib.import_module("litcal_docs.api")
art = importlib.import_module("litcal_docs.artwork_selection")
day = importlib.import_module("litcal_docs.day")
catalog = art.load_artwork(COMPONENT)
years = {}


def get_day(value):
    year = int(value[:4])
    if year not in years:
        with gzip.open(ROOT / f"tests/fixtures/us-{year}.json.gz", "rt") as f:
            days = api.parse_calendar(json.load(f), year)
        assignments = art.allocate(days, *catalog)
        years[year] = {
            "year": year, "days": days, "artwork_assignments": assignments,
            "alternate_assignments": art.allocate_alternates(days, assignments, *catalog),
            "fetched_at": "fixture", "stale": False,
        }
    return day.day_attributes(value, years[year], catalog, years)


PAGE = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root {color-scheme:dark; --primary-text-color:#f4f4f4; --secondary-text-color:#b4b4b4;
 --card-background-color:#242424; --divider-color:#454545; --primary-color:#80cbc4}
* {box-sizing:border-box} body {margin:0;background:#171717;color:#f4f4f4;font:16px system-ui,sans-serif}
ha-card {display:block;background:var(--card-background-color);border:1px solid #454545;border-radius:12px}
.showcase {padding:24px;max-width:1120px;margin:auto}
h1 {font-size:26px;margin:0 0 8px} h2 {font-size:18px;margin:0 0 12px}
p {color:#bdbdbd;margin:0 0 20px;line-height:1.5}
.grid {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.caption {font-size:14px;color:#c4c4c4;margin:8px 0 16px}
.entities {margin-top:18px;padding:16px 20px}
.row {display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-bottom:1px solid #424242}
.row:last-child {border:0} .value {color:#a9d8d1;text-align:right}
.editor {max-width:580px;margin:20px auto;padding:22px}
.preview {display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:start}
</style><script>
customElements.define("ha-card", class extends HTMLElement {
 constructor() { super(); this.attachShadow({mode:"open"}).innerHTML =
 '<style>:host{display:block;box-sizing:border-box;background:var(--card-background-color);border:1px solid var(--divider-color);border-radius:12px}</style><slot></slot>'; }
});
</script><script src="/card.js"></script></head><body>__BODY__
<script>
const today=__TODAY__;
const hass={config:{time_zone:"America/New_York"},locale:{language:"en-US",time_format:"24"},
 states:{"sensor.liturgical_calendar_us_today":{state:today.display_title,attributes:{...today,calendar_kind:"nation",friendly_name:"Liturgical Calendar US Today"}},
 "weather.home":{state:"sunny",attributes:{temperature:42,temperature_unit:"°F"}}},
 callWS:async message=>({response:{day:await (await fetch("/day?date="+message.service_data.date)).json()}})};
const base={entity:"sensor.liturgical_calendar_us_today",weather_entity:"weather.home",
 hour_12:false,artwork_layout:"faded",show_tomorrow:false,show_credit:false};
for (const el of document.querySelectorAll("[data-card]")) {
 const config={...base,...JSON.parse(el.dataset.card)};
 el.setConfig(config); el.hass=hass;
}
</script></body></html>"""


def card(tag, config):
    import html
    return f'<{tag} data-card="{html.escape(json.dumps(config), quote=True)}"></{tag}>'


def body_for(view):
    if view == "clock":
        return card("liturgical-calendar-card", {"height": "480px"})
    if view == "widgets":
        items = "".join(
            f'<section><h2>{name}</h2>{card("liturgical-day-card", {"layout": layout})}'
            f'<div class="caption">{description}</div></section>'
            for name, layout, description in [
                ("Compact", "compact", "Title, rank and season"),
                ("Season", "season", "Season color and label"),
                ("Artwork", "artwork", "Painting with source attribution"),
            ])
        fields = [("Today", "display_title"), ("Season", "season_label"),
                  ("Liturgical color", "colors"), ("Celebration rank", "rank_label"),
                  ("Gospel reading", "gospel")]
        rows = ""
        import html
        for label, key in fields:
            rows += (f'<div class="row"><span>{label}</span>'
                     f'<span class="value" data-field="{key}"></span></div>')
        return (f'<main class="showcase"><h1>Small cards</h1>'
                f'<p>Three layouts from the Liturgical Day card.</p><div class="grid">{items}</div>'
                f'<ha-card class="entities"><h2>Example sensor values</h2>{rows}</ha-card></main>'
                '<script>document.addEventListener("DOMContentLoaded",()=>{const d=__DATA__;'
                'document.querySelectorAll("[data-field]").forEach(e=>{let v=d[e.dataset.field];'
                'e.textContent=Array.isArray(v)?v.join(", "):(v||"Unavailable")})})</script>')
    if view == "preview":
        return ('<main class="showcase"><h1>Date Preview</h1>'
                '<p>Choose a date to inspect its celebration and artwork.</p>'
                + card("liturgical-calendar-preview-card", {"height": "390px", "preview_date": "2026-04-05"})
                + '</main>')
    if view == "editor":
        return ('<main class="editor"><ha-card style="padding:20px"><h1>Card editor</h1>'
                + card("liturgical-calendar-card-editor", {"preview_date": "2026-04-05"})
                + '</ha-card></main>')
    raise ValueError(view)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlparse(self.path)
        query = parse_qs(request.query)
        try:
            if request.path == "/card.js":
                raw = (COMPONENT / "www/liturgical-calendar-card.js").read_bytes()
                mime = "text/javascript"
            elif request.path.startswith("/liturgical_calendar_static/art/"):
                raw = (COMPONENT / "www/art" / Path(request.path).name).read_bytes()
                mime = "image/webp"
            elif request.path == "/day":
                raw = json.dumps(get_day(query["date"][0])).encode()
                mime = "application/json"
            else:
                value = query.get("date", ["2026-12-26"])[0]
                data = get_day(value)
                body = body_for(request.path.strip("/") or "clock")
                body = body.replace("__DATA__", json.dumps(data).replace("<", "\\u003c"))
                raw = PAGE.replace("__BODY__", body).replace(
                    "__TODAY__", json.dumps(data).replace("<", "\\u003c")).encode()
                mime = "text/html; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.end_headers()
            self.wfile.write(raw)
        except Exception as err:
            self.send_error(500, str(err))

    def log_message(self, *_args):
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chrome", action="store_true", help="Use installed Google Chrome")
    args = parser.parse_args()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    with sync_playwright() as p:
        browser = p.chromium.launch(**({"channel": "chrome"} if args.chrome else {}))
        for name, view, date, size in [
            ("clock-stephen.png", "clock", "2026-12-26", (960, 480)),
            ("clock-easter.png", "clock", "2026-04-05", (960, 480)),
            ("clock-lent.png", "clock", "2026-02-18", (960, 480)),
            ("widgets.png", "widgets", "2026-01-28", (1080, 900)),
            ("date-preview.png", "preview", "2026-12-26", (960, 610)),
            ("card-editor.png", "editor", "2026-12-26", (720, 900)),
        ]:
            page = browser.new_page(viewport={"width": size[0], "height": size[1]},
                                    device_scale_factor=1, timezone_id="America/New_York")
            page.clock.set_fixed_time(date + "T14:41:00Z")
            page.goto(f"{base}/{view}?date={date}", wait_until="networkidle")
            page.evaluate("Promise.all(Array.from(document.images).map(i => i.decode().catch(()=>{})))")
            # Shadow DOM artwork is loaded asynchronously.
            page.wait_for_function("""() => {
              const elements = [...document.querySelectorAll('[data-card]')];
              const ready = el => {
                const root=el.shadowRoot;
                if (!root) return false;
                const child=root.querySelector('liturgical-calendar-card');
                if (child) return ready(child) && !child.shadowRoot.querySelector('.preview-status')?.textContent.includes('Loading');
                const img=root.querySelector('img');
                return !img || img.hidden || (img.complete && img.naturalWidth > 0) || !img.getAttribute('src');
              };
              return elements.every(ready) && !document.body.textContent.includes('Loading preview');
            }""")
            page.screenshot(path=str(OUTPUT / name), full_page=(view == "editor"))
            print(name)
            page.close()
        browser.close()
    server.shutdown()


if __name__ == "__main__":
    main()
