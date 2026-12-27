"""Report coverage of named API celebrations without changing the catalog.

Usage: python3 tools/audit_artwork.py events.json
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "custom_components/liturgical_calendar"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("events", type=Path, help="Liturgical Calendar /events JSON")
    args = parser.parse_args()
    events = json.loads(args.events.read_text())["litcal_events"]
    catalog = json.loads((ROOT / "artwork.json").read_text())
    named = {e["event_key"]: e for e in events if e.get("grade", 0) >= 2}
    missing = [e for k, e in named.items() if k not in catalog]
    files = defaultdict(list)
    for key in named:
        if key in catalog:
            files[catalog[key]["file"]].append(key)
    print(f"Named celebrations with artwork: {len(named) - len(missing)}/{len(named)}")
    for file, keys in files.items():
        if len(keys) > 1:
            print(f"Shared artwork {file}: {', '.join(keys)}")
    for event in missing:
        print(f"Missing [{event['grade']}] {event['event_key']}: {event['name']}")


if __name__ == "__main__":
    main()
