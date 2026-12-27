"""Find reviewable, public-domain artwork from Wikipedia's free lead images.

Run with a public network connection and a descriptive Wikimedia User-Agent.
This produces candidates for review, never changes the live catalog.
"""
import argparse
import hashlib
import html
import json
import re
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

USER_AGENT = "LiturgicalCalendarHA/0.1 (Home Assistant liturgical artwork research)"
ROOT = Path(__file__).resolve().parents[1]
WIKI = "https://en.wikipedia.org/w/api.php"
COMMONS = "https://commons.wikimedia.org/w/api.php"


def request_json(endpoint, **params):
    """Respect Wikimedia throttling and stop on persistent errors."""
    url = endpoint + "?" + urlencode({**params, "format": "json", "formatversion": 2})
    for attempt in range(5):
        time.sleep(1.1)
        try:
            with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=45) as response:
                data = json.load(response)
            if "error" in data:
                raise ValueError(data["error"].get("info", str(data["error"])))
            return data
        except HTTPError as err:
            if err.code not in (429, 503) or attempt == 4:
                raise
            time.sleep(min(120, int(err.headers.get("Retry-After", 15 * (attempt + 1)))))


def clean(value):
    """Remove Commons metadata markup from attribution."""
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", str(value or ""))).split())


def chunks(values, size=40):
    for i in range(0, len(values), size):
        yield values[i:i + size]


def titles_for(event):
    name = re.sub(r"^\s*\[\s*US\s*\]\s*", "", event["name"]).split(",")[0].strip()
    titles = [name]
    if name.startswith("Saint "):
        titles.append(name.removeprefix("Saint "))
    return list(dict.fromkeys(titles))


def historical_art(page):
    """Require explicit historical-art and public-domain evidence."""
    info = (page.get("imageinfo") or [{}])[0]
    meta = info.get("extmetadata", {})
    cats = " ".join(c["title"].lower() for c in page.get("categories", []))
    license_name = clean(meta.get("LicenseShortName", {}).get("value"))
    license_code = clean(meta.get("License", {}).get("value")).lower()
    historical = "pd-old-" in cats or "pd-old-" in license_code
    medium = bool(re.search(r"paintings?\b|frescoes?\b|illuminated manuscripts?\b|woodcuts?\b|engravings?\b|mosaics?\b|icons? of\b", cats))
    if license_name.lower() not in ("public domain", "cc0") or not historical or not medium:
        return None
    if info.get("mime") not in ("image/jpeg", "image/png", "image/webp"):
        return None
    if min(info.get("width", 0), info.get("height", 0)) < 250:
        return None
    date = clean(meta.get("DateTimeOriginal", {}).get("value"))
    years = re.findall(r"\b(1[0-9]{3}|20[0-9]{2})\b", date)
    if years and min(map(int, years)) > 1929:
        return None
    return {
        "commons_title": page["title"],
        "title": clean(meta.get("ObjectName", {}).get("value"))[:180] or page["title"][5:],
        "artist": clean(meta.get("Artist", {}).get("value"))[:180] or "Unknown artist",
        "source": info.get("descriptionurl"),
        "original_url": info.get("url"),
        "license": license_name,
        "license_code": license_code,
        "date": date[:120],
        "width": info["width"], "height": info["height"],
    }


def discover(events):
    all_titles = list(dict.fromkeys(t for e in events for t in titles_for(e)))
    pages, redirects = {}, {}
    for batch in chunks(all_titles):
        data = request_json(WIKI, action="query", titles="|".join(batch),
                            redirects=1, prop="pageprops")
        query = data.get("query", {})
        redirects.update({x["from"]: x["to"] for x in query.get("normalized", []) + query.get("redirects", [])})
        pages.update({p["title"]: p for p in query.get("pages", []) if "missing" not in p})

    subjects = {}
    for event in events:
        for title in titles_for(event):
            seen = set()
            while title in redirects and title not in seen:
                seen.add(title)
                title = redirects[title]
            page = pages.get(title, {})
            props = page.get("pageprops", {})
            if props.get("disambiguation") is None and props.get("page_image_free"):
                subjects[event["event_key"]] = (title, props["page_image_free"], props.get("wikibase_item"))
                break

    files = list(dict.fromkeys(v[1] for v in subjects.values()))
    art = {}
    for batch in chunks(files, 25):
        data = request_json(COMMONS, action="query", titles="|".join("File:" + f for f in batch),
                            redirects=1, prop="imageinfo|categories", cllimit=500,
                            iiprop="url|size|mime|extmetadata")
        query = data.get("query", {})
        aliases = {x["from"]: x["to"] for x in query.get("normalized", []) + query.get("redirects", [])}
        for page in query.get("pages", []):
            result = historical_art(page)
            if result:
                art[page["title"].removeprefix("File:")] = result
        for old, new in aliases.items():
            if new.removeprefix("File:") in art:
                art[old.removeprefix("File:")] = art[new.removeprefix("File:")]

    results = {}
    for event in events:
        key = event["event_key"]
        subject = subjects.get(key)
        candidate = art.get(subject[1]) if subject else None
        results[key] = {
            "celebration": event["name"], "grade": event["grade"],
            "wikipedia": subject[0] if subject else None,
            "wikidata": subject[2] if subject else None,
            "candidate": candidate,
            "status": "review" if candidate else "needs_artwork",
        }
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("events", type=Path, help="Liturgical Calendar /events JSON")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = json.loads(args.events.read_text())
    events = [e for e in data["litcal_events"] if e.get("grade", 0) >= 2]
    results = discover(events)
    args.output.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    print(f"{sum(v['status'] == 'review' for v in results.values())}/{len(results)} candidates for review")
