"""Allocate distinct, attributed artworks to the primary days of a civil year.

Exact event matches are reserved first. Other days receive clearly labelled
biblical illustrations selected by season and celebration type.
"""
from hashlib import sha256
import json
from pathlib import Path


def load_artwork(root):
    """Load bundled metadata away from the Home Assistant event loop."""
    root = Path(root)
    exact = json.loads((root / "artwork.json").read_text())
    scenes = json.loads((root / "scenes.json").read_text())
    focus_path = root / "artwork_focus.json"
    if focus_path.exists():
        focus = json.loads(focus_path.read_text())
        for art in (*exact.values(), *scenes.values()):
            if art.get("file") in focus:
                art["focus"] = focus[art["file"]]
    return exact, scenes


def _identity(art):
    # A file is the installed work. Source catches the same work under two names.
    return (" ".join(art.get("title", "").casefold().split()),
            " ".join(art.get("artist", "").casefold().split())) if art.get("title") else art["file"]


# These are thematic associations, not claims that an artwork depicts the
# Gospel passage. A source catalog may optionally provide explicit scripture
# references or event keys for stronger, reviewed matches.
_WEEKDAY_DEVOTIONS = {
    "Monday": ("prayer", "mercy"),
    "Tuesday": ("teaching", "christ"),
    "Wednesday": ("mercy", "teaching"),
    "Thursday": ("eucharist", "teaching"),
    "Friday": ("cross", "passion"),
    "Saturday": ("mary", "prayer"),
}


def _preferences(event):
    season = event.get("season", "")
    name = event.get("name", "").lower()
    grade = event.get("grade", 0)
    key = event.get("event_key", "")
    if grade >= 2 and (key.startswith("St") or "saint" in name or "blessed" in name):
        if "martyr" in name:
            return ("cross", "passion", "christ", "mercy")
        if "virgin" in name or "nun" in name:
            return ("mary", "prayer", "christ")
        if "angel" in name:
            return ("angel", "glory", "christ")
        if any(word in name for word in ("doctor", "bishop", "pope", "priest", "apostle")):
            return ("teaching", "christ", "mercy", "prayer")
        return ("mercy", "prayer", "christ", "teaching")
    # Season takes precedence over weekday devotions.
    if season == "ADVENT":
        return ("prophecy", "advent", "mary", "angel", "nativity", "christ")
    if season == "CHRISTMAS":
        return ("nativity", "mary", "advent", "angel", "christ")
    if season == "LENT":
        return ("penitence", "passion", "cross", "prophecy", "prayer", "christ")
    if season == "EASTER_TRIDUUM":
        return ("eucharist", "passion", "cross", "prayer")
    if season == "EASTER":
        return ("easter", "glory", "mercy", "teaching", "christ")
    weekday = next((d for d in _WEEKDAY_DEVOTIONS if d in key or d.lower() in name), None)
    return tuple(dict.fromkeys((*_WEEKDAY_DEVOTIONS.get(weekday, ()),
                               "teaching", "mercy", "christ", "prayer", "prophecy")))


def _scene_score(event, art, preferences):
    themes = art.get("themes", [])
    scores = [len(preferences) - n for n, tag in enumerate(preferences) if tag in themes]
    if not scores and not gospel_match(event, art) and event.get("event_key") not in art.get("event_keys", []):
        return 0
    score = max(scores, default=1) * 10
    if event.get("event_key") in art.get("event_keys", []):
        score += 1000
    if gospel_match(event, art):
        score += 500
    # Prefer reviewed recognizable works only within an equally relevant match.
    if art.get("curated"):
        score += 2
    return score


def allocate(days, exact, scenes):
    """Return date -> (art key, match kind). Never repeat a work in the year."""
    assigned = {}
    used = set()
    pending = []
    for day, event in sorted(days.items()):
        key = event["event_key"]
        art = exact.get(key)
        if art and _identity(art) not in used:
            assigned[day] = (key, "event")
            used.add(_identity(art))
        else:
            pending.append((day, event))

    # Rank only scenes with a relevant documented theme. Stable hashing breaks
    # ties consistently across refreshes without depending on Python hash seeds.
    options = {}
    for day, event in pending:
        prefs = _preferences(event)
        ranked = []
        for key, art in scenes.items():
            tags = art.get("themes", [])
            score = _scene_score(event, art, prefs)
            if not score or _identity(art) in used:
                continue
            tie = sha256((event["event_key"] + "|" + key).encode()).digest()
            ranked.append((score, tie, key))
        ranked.sort(reverse=True)
        options[day] = [key for _, _, key in ranked]

    # Assign the most constrained dates first. An augmenting path can move a
    # previous illustration when it is the only choice for another date.
    owners = {}
    chosen = {}
    def place(day, visited):
        for key in options[day]:
            identity = _identity(scenes[key])
            if identity in visited:
                continue
            visited.add(identity)
            owner = owners.get(identity)
            if owner is None or place(owner, visited):
                owners[identity] = day
                chosen[day] = key
                return True
        return False

    for day in sorted(options, key=lambda d: (len(options[d]), d)):
        place(day, set())
    for day, key in chosen.items():
        assigned[day] = (key, "thematic")
    return assigned


def artwork_for(day, assignments, exact, scenes):
    """Resolve an allocated work without claiming a thematic scene is a saint."""
    pair = assignments.get(day)
    if not pair:
        return None
    key, match = pair
    art = (exact if match == "event" else scenes).get(key)
    if not art:
        return None
    return {**art, "match": match}

# Reviewed subject-to-passage associations. These identify the depicted episode.
# A match is only used when the calendar supplies the corresponding Gospel.
GOSPEL_SCENES = {
    "wedding at cana": ("John 2:1-11",),
    "christ and the woman of samaria": ("John 4:5-42", "John 4:5-15"),
    "raising of lazarus": ("John 11:1-45", "John 11:3-7,17,20-27,33b-45"),
    "incredulity of saint thomas": ("John 20:19-31",),
    "supper at emmaus": ("Luke 24:13-35",),
    "transfiguration": ("Matthew 17:1-9", "Mark 9:2-10", "Luke 9:28b-36"),
    "baptism of christ": ("Matthew 3:13-17", "Mark 1:7-11", "Luke 3:15-16,21-22", "John 1:29-34"),
    "last supper": ("Matthew 26:14-25", "Mark 14:12-16,22-26", "Luke 22:14-23:56", "John 13:1-15"),
    "adoration of the magi": ("Matthew 2:1-12",),
    "annunciation": ("Luke 1:26-38",),
    "visitation": ("Luke 1:39-56",),
    "presentation of christ in the temple": ("Luke 2:22-40",),
    "christ among the doctors": ("Luke 2:41-52",),
    "christ healing the blind": ("John 9:1-41", "Mark 10:46-52"),
    "christ and the woman taken in adultery": ("John 8:1-11",),
    "the tribute money": ("Matthew 22:15-21", "Mark 12:13-17", "Luke 20:20-26"),
    "christ blessing the children": ("Matthew 19:13-15", "Mark 10:13-16", "Luke 18:15-17"),
    "christ in the wilderness": ("Matthew 4:1-11", "Mark 1:12-15", "Luke 4:1-13"),
    "christ's entry into jerusalem": ("Matthew 21:1-11", "Mark 11:1-10", "Luke 19:28-40", "John 12:12-16"),
}


def _gospel_refs(art):
    refs = list(art.get("gospel_refs", []))
    title = art.get("title", "").casefold()
    for subject, passages in GOSPEL_SCENES.items():
        if subject in title:
            refs.extend(passages)
    return refs


def _normalize_ref(ref):
    return "".join(ref.casefold().replace("–", "-").replace("—", "-").split())


def gospel_match(event, art):
    """Match explicit references only, avoiding guesses from an unrelated passage."""
    readings = event.get("readings") or {}
    gospel = event.get("gospel") or (readings.get("gospel") if isinstance(readings, dict) else None)
    if not isinstance(gospel, str) or not gospel.strip():
        return False
    return _normalize_ref(gospel) in {_normalize_ref(r) for r in _gospel_refs(art)}


def allocate_alternates(days, primary, exact, scenes):
    """Reserve unused exact works for alternate celebrations after primary days."""
    used = set()
    for key, kind in primary.values():
        art = (exact if kind == "event" else scenes).get(key)
        if art:
            used.add(_identity(art))
    result = {}
    for day, event in sorted(days.items()):
        alternates = []
        for alternate in event.get("other_events", []):
            key = alternate.get("event_key")
            art = exact.get(key)
            if art and _identity(art) not in used:
                used.add(_identity(art))
                alternates.append((key, "event"))
            else:
                alternates.append(None)
        if alternates:
            result[day] = alternates
    return result
