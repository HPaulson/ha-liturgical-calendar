"""Display labels for the Roman calendar, preserving source metadata."""
import re

RANKS = {0: "Weekday", 1: "Commemoration", 2: "Optional memorial",
         3: "Memorial", 4: "Feast", 5: "Feast of the Lord",
         6: "Solemnity", 7: ""}
TITLES = {"Christmas": "Nativity of the Lord", "Easter": "Resurrection of the Lord",
          "ImmaculateConception": "Immaculate Conception of the Blessed Virgin Mary"}

def presentation(event):
    """Return concise display fields without altering the API's names or rank."""
    key = event.get("event_key", "")
    title = re.sub(r"^\s*\[\s*(?:US|USA)\s*\]\s*", "", TITLES.get(key, event.get("name", "")), flags=re.I).strip()
    season = event.get("season_label", "").strip()
    grade = event.get("grade", 0)
    rank = RANKS.get(grade, "")
    if "sunday" in title.casefold() or key.startswith(("OrdSunday", "AdventSunday", "Lent", "EasterSunday")):
        rank = ""
    if grade == 0:
        rank = ""
    # A title containing the season already communicates it.
    if season and re.search(r"\b" + re.escape(season) + r"\b", title, re.I):
        season = ""
    parts = [s for s in (season, rank) if s and s.casefold() not in title.casefold()]
    return {"display_title": title, "display_subtitle": " · ".join(parts),
            "rank_label": RANKS.get(grade, "")}


def upcoming_summary(day, years):
    """Return the next day's concise metadata from already cached years only."""
    from datetime import date, timedelta
    tomorrow = date.fromisoformat(day) + timedelta(days=1)
    cached = years.get(str(tomorrow.year), {})
    event = cached.get("days", {}).get(tomorrow.isoformat())
    if not event:
        return None
    return {
        "date": tomorrow.isoformat(),
        "display_title": event.get("display_title", event.get("name", "")),
        "display_subtitle": event.get("display_subtitle", ""),
        "event_key": event.get("event_key", ""),
        "season": event.get("season", ""),
        "colors": event.get("colors", []),
        "grade": event.get("grade", 0),
    }
