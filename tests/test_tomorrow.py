"""Test cached next-day summaries across year boundaries."""
import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / "custom_components/liturgical_calendar/presentation.py"
spec = importlib.util.spec_from_file_location("presentation", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class TomorrowTests(unittest.TestCase):
    def test_cached_next_year(self):
        years = {"2027": {"days": {"2027-01-01": {
            "display_title": "Mary, Mother of God", "display_subtitle": "Solemnity",
            "event_key": "MaryMotherOfGod", "season": "CHRISTMAS", "colors": ["white"],
            "grade": 6, "other_events": [],
        }}}}
        result = module.upcoming_summary("2026-12-31", years)
        self.assertEqual(result["date"], "2027-01-01")
        self.assertEqual(result["display_title"], "Mary, Mother of God")
        self.assertNotIn("other_events", result)

    def test_missing_cached_year_or_day(self):
        self.assertIsNone(module.upcoming_summary("2026-12-31", {}))
        self.assertIsNone(module.upcoming_summary("2026-01-01", {"2026": {"days": {}}}))
