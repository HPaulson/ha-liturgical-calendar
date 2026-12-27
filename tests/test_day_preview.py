"""The preview and live sensor share the same display data."""
import importlib
import sys
import types
import unittest

from test_year_artwork import ROOT, api, selection

day = importlib.import_module("litcal_v1.day")


class DayPreviewTests(unittest.TestCase):
    def test_attributes_include_artwork_and_alternates(self):
        event = {"event_key": "A", "name": "A", "display_title": "A",
                 "other_events": [{"event_key": "B", "name": "B", "grade": 2}]}
        art = {"file": "a.webp", "title": "A painting"}
        other = {"file": "b.webp", "title": "B painting"}
        data = {"days": {"2028-04-16": event},
                "artwork_assignments": {"2028-04-16": ("A", "event")},
                "alternate_assignments": {"2028-04-16": [("B", "event")]},
                "fetched_at": "2026-01-01", "stale": False}
        result = day.day_attributes("2028-04-16", data, ({"A": art, "B": other}, {}), {})
        self.assertEqual(result["date"], "2028-04-16")
        self.assertEqual(result["artwork"]["url"], "/liturgical_calendar_static/art/a.webp")
        self.assertEqual(result["other_events"][0]["artwork"]["title"], "B painting")
        self.assertEqual(result["other_events"][0]["rank_label"], "Optional memorial")
        self.assertIsNone(day.day_attributes("2028-04-17", data, ({}, {}), {}))

    def test_missing_art_is_safe(self):
        data = {"days": {"2026-01-01": {"name": "Day", "other_events": []}}}
        result = day.day_attributes("2026-01-01", data, ({}, {}), {})
        self.assertIsNone(result["artwork"])
        self.assertEqual(result["other_events"], [])

class YearCacheTests(unittest.TestCase):
    def test_live_year_and_recent_previews_are_retained(self):
        retain = importlib.import_module("litcal_v1.year_cache").retain_years
        years = dict.fromkeys(["2026", "2027", "2028", "2040", "2041"])
        self.assertEqual(set(retain(years, 2026)), {"2026", "2040", "2041"})
        self.assertEqual(len(retain({"2028": None, "2029": None}, 2026)), 2)
