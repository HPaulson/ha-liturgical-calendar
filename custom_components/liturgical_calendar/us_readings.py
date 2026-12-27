"""Supplement missing US calendar references from Catholic Readings API."""
import asyncio
import re
import unicodedata

from aiohttp import ClientError

from .usccb_readings import parse_usccb_page

BASE = "https://cpbjr.github.io/catholic-readings-api"
FIELDS = {
    "firstReading": "first_reading",
    "psalm": "responsorial_psalm",
    "secondReading": "second_reading",
    "gospel": "gospel",
}


def _name_words(name):
    """Normalize names for a conservative comparison between calendars."""
    name = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode().lower()
    words = re.findall(r"[a-z0-9]+", name)
    aliases = {"st": "saint", "sts": "saints"}
    return {aliases.get(word, word) for word in words if word not in {"the", "of", "and"}}


def same_celebration(primary, supplement):
    """Require matching names; never substitute readings for a different feast."""
    a, b = _name_words(primary), _name_words(supplement)
    # The US dataset shortens this particular title to "Holy Family".
    holy_family = _name_words("Holy Family")
    full_title = _name_words("Holy Family of Jesus Mary and Joseph")
    return bool(a and b and (a == b or {frozenset(a), frozenset(b)} ==
                             {frozenset(holy_family), frozenset(full_title)}))


async def async_readings(session, day, name):
    """Return citations only when the US day's celebration matches."""
    year, month, date = day.split("-")
    official = f"https://bible.usccb.org/bible/readings/{month}{date}{year[2:]}.cfm"
    try:
        async with asyncio.timeout(8):
            async with session.get(official, headers={"Accept": "text/html"}) as response:
                response.raise_for_status()
                page = parse_usccb_page(await response.text(), day)
        if page and same_celebration(name, page[0]):
            refs = page[1]
            return {"readings": refs, "gospel": refs["gospel"], "readings_source": official}
    except (ClientError, TimeoutError, ValueError, TypeError, UnicodeError):
        pass
    # The open calendar dataset is a fallback when the official page is
    # unavailable or cannot be matched safely.
    suffix = f"{year}/{month}-{date}.json"
    try:
        async with asyncio.timeout(15):
            async with session.get(f"{BASE}/liturgical-calendar/{suffix}") as response:
                response.raise_for_status()
                calendar = await response.json(content_type=None)
            celebration = calendar.get("celebration") or {}
            if calendar.get("date") != day or not same_celebration(name, celebration.get("name", "")):
                return None
            async with session.get(f"{BASE}/readings/{suffix}") as response:
                response.raise_for_status()
                data = await response.json(content_type=None)
        if data.get("date") != day:
            return None
        raw = data.get("readings") or {}
        refs = {target: value.strip() for key, target in FIELDS.items()
                if isinstance((value := raw.get(key)), str) and value.strip() and len(value) <= 200}
        if not refs.get("first_reading") or not refs.get("gospel"):
            return None
        return {"readings": refs, "gospel": refs["gospel"],
                "readings_source": "https://github.com/cpbjr/catholic-readings-api"}
    except (ClientError, TimeoutError, ValueError, TypeError, AttributeError):
        return None
