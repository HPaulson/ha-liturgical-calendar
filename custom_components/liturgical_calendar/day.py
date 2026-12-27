"""Build the same display data for live sensors and date previews."""
from .artwork_selection import artwork_for
from .const import STATIC_URL
from .presentation import presentation, upcoming_summary


def day_attributes(day, data, catalog, years):
    """Return a JSON-serializable celebration for an allocated calendar day."""
    event = data["days"].get(day)
    if not event:
        return None
    art = artwork_for(day, data.get("artwork_assignments", {}), *catalog)
    exact, _scenes = catalog
    pairs = data.get("alternate_assignments", {}).get(day, [])
    alternates = []
    for index, alternate in enumerate(event.get("other_events", [])):
        pair = pairs[index] if index < len(pairs) else None
        alternate_art = exact.get(pair[0]) if pair else None
        alternates.append({
            **alternate, **presentation(alternate),
            "artwork": ({**alternate_art, "match": "event",
                         "url": f"{STATIC_URL}/art/{alternate_art['file']}"}
                        if alternate_art else None),
        })
    tomorrow = upcoming_summary(day, years)
    return {
        **event, "other_events": alternates,
        **({"tomorrow": tomorrow} if tomorrow else {}), "date": day,
        "artwork": ({**art, "url": f"{STATIC_URL}/art/{art['file']}"} if art else None),
        "cache_stale": data.get("stale", False),
        "fetched_at": data.get("fetched_at"),
    }
