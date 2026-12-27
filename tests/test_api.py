"""Run with python3 -m unittest discover -s tests."""
import importlib
from pathlib import Path
import sys
import types
import unittest

# Import the pure parser without requiring Home Assistant in the test environment.
COMPONENT = Path(__file__).resolve().parents[1] / "custom_components/liturgical_calendar"
package = types.ModuleType("litcal_test")
package.__path__ = [str(COMPONENT)]
sys.modules[package.__name__] = package
api = importlib.import_module("litcal_test.api")


def event(key, day, grade=0, season="ORDINARY_TIME", **extra):
    return {"event_key": key, "name": key, "date": day + "T00:00:00+00:00",
            "grade": grade, "liturgical_season": season, "color": ["white"], **extra}


class CalendarTests(unittest.TestCase):
    def test_common_identifiers_are_preserved(self):
        data = api.parse_calendar({"litcal": [
            event("SaintExample", "2026-04-01", 3, common=["CommonOfMartyrs", 12]),
        ]}, 2026)
        self.assertEqual(data["2026-04-01"]["common"], ["CommonOfMartyrs"])

    def test_urls(self):
        self.assertIn("/calendar/2027?year_type=CIVIL", api.calendar_url("general", "", 2027))
        self.assertIn("/calendar/nation/US/2027?year_type=CIVIL", api.calendar_url("nation", "US", 2027))
        self.assertIn("/calendar/diocese/ROME/2027", api.calendar_url("diocese", "ROME", 2027))

    def test_rejects_bad_ids(self):
        for kind, ident in [("nation", "../US"), ("other", "US"), ("diocese", "")]:
            with self.assertRaises(ValueError):
                api.calendar_url(kind, ident, 2027)

    def test_precedence_and_vigils(self):
        payload = {"litcal": [
            event("Weekday", "2027-03-25"), event("Vigil", "2027-03-25", 7, is_vigil_mass=True),
            event("Annunciation", "2027-03-25", 6), event("Commemoration", "2027-03-25", 1),
            event("Outside", "2026-03-25", 7),
        ]}
        days = api.parse_calendar(payload, 2027)
        self.assertEqual(list(days), ["2027-03-25"])
        self.assertEqual(days["2027-03-25"]["event_key"], "Annunciation")
        self.assertEqual(len(days["2027-03-25"]["other_events"]), 2)

    def test_weekday_over_commemoration(self):
        days = api.parse_calendar({"litcal": [event("Commemoration", "2026-12-29", 1),
                                               event("Weekday", "2026-12-29", 0)]}, 2026)
        self.assertEqual(days["2026-12-29"]["event_key"], "Weekday")

    def test_christmas_octave(self):
        days = api.parse_calendar({"litcal": [event("Christmas", "2026-12-25", 7, "CHRISTMAS"),
                                               event("Stephen", "2026-12-26", 4, "CHRISTMAS")]}, 2026)
        self.assertEqual(days["2026-12-25"]["octave_day"], 1)
        self.assertEqual(days["2026-12-26"]["octave_day"], 2)
        jan = api.parse_calendar({"litcal": [event("Mary", "2027-01-01", 6, "CHRISTMAS")]}, 2027)
        self.assertEqual(jan["2027-01-01"]["octave_day"], 8)

    def test_easter_octave(self):
        days = api.parse_calendar({"litcal": [event("Easter", "2027-03-28", 7, "EASTER"),
                                               event("Monday", "2027-03-29", 7, "EASTER"),
                                               event("Next", "2027-04-05", 0, "EASTER")]}, 2027)
        self.assertEqual(days["2027-03-29"]["octave_day"], 2)
        self.assertNotIn("octave", days["2027-04-05"])

    def test_invalid_payload(self):
        for payload in [{}, {"litcal": []}, {"litcal": [{"date": "invalid"}]}]:
            with self.assertRaises(ValueError):
                api.parse_calendar(payload, 2027)


if __name__ == "__main__":
    unittest.main()
