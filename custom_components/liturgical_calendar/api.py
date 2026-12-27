"""Calendar parsing and API URL construction, independent of Home Assistant."""
from collections import defaultdict
from datetime import date, timedelta
import re
from urllib.parse import quote

from .const import API
from .presentation import presentation

SEASONS = {
    "ADVENT": "Advent",
    "CHRISTMAS": "Christmas",
    "LENT": "Lent",
    "EASTER_TRIDUUM": "Easter Triduum",
    "EASTER": "Easter",
    "ORDINARY_TIME": "Ordinary Time",
}
# A weekday takes precedence over an optional commemoration.
PRIORITY = {7: 8, 6: 7, 5: 6, 4: 5, 3: 4, 2: 3, 0: 2, 1: 1}
READING_KEYS = ("first_reading", "responsorial_psalm", "second_reading",
                "gospel_acclamation", "gospel")


def reading_references(raw):
    """Keep only reference strings supplied for the daytime Mass."""
    readings = raw if isinstance(raw, dict) else {}
    if isinstance(readings.get("day"), dict):
        readings = readings["day"]
    return {key: value.strip() for key in READING_KEYS
            if isinstance((value := readings.get(key)), str) and value.strip()}


ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def calendar_url(kind: str, calendar_id: str, year: int) -> str:
    """Return a civil-year endpoint for the selected calendar."""
    if kind == "general":
        path = f"/calendar/{year}"
    elif kind in ("nation", "diocese") and ID_PATTERN.fullmatch(calendar_id):
        path = f"/calendar/{kind}/{quote(calendar_id, safe='')}/{year}"
    else:
        raise ValueError("Invalid calendar selection")
    return f"{API}{path}?year_type=CIVIL"


def parse_calendar(payload: dict, year: int) -> dict:
    """Group daytime celebrations by local calendar date, excluding vigil Masses."""
    if not isinstance(payload, dict) or not isinstance(payload.get("litcal"), list):
        raise ValueError("Invalid calendar response")
    groups = defaultdict(list)
    for raw in payload["litcal"]:
        if not isinstance(raw, dict) or raw.get("is_vigil_mass"):
            continue
        try:
            day = date.fromisoformat(str(raw["date"])[:10])
            grade = int(raw.get("grade", 0))
            key, name = str(raw["event_key"]), str(raw["name"])
        except (KeyError, TypeError, ValueError):
            continue
        if day.year != year or not key or not name:
            continue
        season = str(raw.get("liturgical_season", ""))
        colors = raw.get("color") or []
        readings = reading_references(raw.get("readings"))
        gospel = readings.get("gospel", "")
        groups[day.isoformat()].append({
            "event_key": key, "name": name, "grade": grade,
            "grade_label": raw.get("grade_lcl") or "",
            "season": season, "season_label": SEASONS.get(season, season),
            "colors": colors if isinstance(colors, list) else [],
            "common": [item for item in raw.get("common", []) if isinstance(item, str)]
                      if isinstance(raw.get("common"), list) else [],
            "gospel": gospel, "readings": readings,
        })
    if not groups:
        raise ValueError("Calendar response contains no dates for requested year")
    result = {}
    for day, events in groups.items():
        events.sort(key=lambda event: PRIORITY.get(event["grade"], 0), reverse=True)
        result[day] = {**events[0], "other_events": events[1:]}
    easter = next((date.fromisoformat(d) for d, e in result.items()
                   if e["event_key"] == "Easter"), None)
    for day, event in result.items():
        current = date.fromisoformat(day)
        christmas = date(current.year, 12, 25)
        if current.month == 1:
            christmas = date(current.year - 1, 12, 25)
        if 0 <= (current - christmas).days <= 7 and event["season"] == "CHRISTMAS":
            event["octave"] = "Christmas Octave"
            event["octave_day"] = (current - christmas).days + 1
        elif easter and 0 <= (current - easter).days <= 7 and event["season"] == "EASTER":
            event["octave"] = "Easter Octave"
            event["octave_day"] = (current - easter).days + 1
    for event in result.values():
        event.update(presentation(event))
    return result


def celebrations_in_range(days, start, end, min_grade=0):
    """Summarize primary celebrations within inclusive ISO date bounds."""
    return [
        {"date": day, "title": event.get("display_title") or event.get("name", ""),
         "event_key": event.get("event_key", ""), "grade": event.get("grade", 0),
         "rank": event.get("rank_label", ""), "colors": event.get("colors", []),
         "season": event.get("season_label", "")}
        for day, event in sorted(days.items())
        if start <= day <= end and event.get("grade", 0) >= min_grade
    ]
