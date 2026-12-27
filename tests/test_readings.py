"""Tests for reference extraction and upcoming summaries."""
from test_api import api, event
import unittest


class ReadingTests(unittest.TestCase):
    def test_references_and_legacy_gospel(self):
        raw = {"first_reading": " Isaiah 2:1-5 ", "responsorial_psalm": "Psalm 122",
               "second_reading": "", "gospel": "Matthew 24:37-44", "text": "ignored"}
        days = api.parse_calendar({"litcal": [event("Sunday", "2026-11-29", 5, readings=raw)]}, 2026)
        result = days["2026-11-29"]
        self.assertEqual(result["gospel"], "Matthew 24:37-44")
        self.assertEqual(result["readings"]["first_reading"], "Isaiah 2:1-5")
        self.assertNotIn("second_reading", result["readings"])
        self.assertNotIn("text", result["readings"])

    def test_multiple_mass_forms_and_missing_data(self):
        refs = api.reading_references({"night": {"gospel": "Luke 2:1-14"},
                                       "day": {"gospel": "John 1:1-18"}})
        self.assertEqual(refs, {"gospel": "John 1:1-18"})
        for value in [None, "", [], {"gospel": 42}, {"day": {}}]:
            self.assertEqual(api.reading_references(value), {})

    def test_upcoming_inclusive_sorted_and_filtered(self):
        days = {"2027-01-02": {"name": "Memorial", "grade": 3},
                "2026-12-31": {"name": "Weekday", "grade": 0},
                "2027-01-01": {"name": "Mary", "display_title": "Mary, Mother of God", "grade": 6}}
        results = api.celebrations_in_range(days, "2026-12-31", "2027-01-02", 4)
        self.assertEqual([r["title"] for r in results], ["Mary, Mother of God"])
        self.assertEqual(results[0]["date"], "2027-01-01")
        self.assertEqual(len(api.celebrations_in_range(days, "2026-12-31", "2027-01-02")), 3)


if __name__ == "__main__":
    unittest.main()
