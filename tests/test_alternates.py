"""Alternate celebrations retain primary artwork priority and uniqueness."""
import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / "custom_components/liturgical_calendar/artwork_selection.py"
spec = importlib.util.spec_from_file_location("artwork_selection", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class AlternateArtworkTests(unittest.TestCase):
    def test_primary_and_alternate_works_are_never_repeated(self):
        exact = {
            "primary": {"title": "Primary", "artist": "A", "file": "a.webp"},
            "optional": {"title": "Optional", "artist": "B", "file": "b.webp"},
            "alias": {"title": "Optional", "artist": "B", "file": "c.webp"},
        }
        days = {
            "2026-01-01": {"other_events": [{"event_key": "optional"}, {"event_key": "alias"}]},
            "2026-01-02": {"other_events": [{"event_key": "primary"}, {"event_key": "missing"}]},
        }
        result = module.allocate_alternates(days, {"2026-01-03": ("primary", "event")}, exact, {})
        self.assertEqual(result["2026-01-01"], [("optional", "event"), None])
        self.assertEqual(result["2026-01-02"], [None, None])

    def test_primary_thematic_work_is_reserved(self):
        art = {"title": "Same", "artist": "A", "file": "a.webp"}
        days = {"2026-01-01": {"other_events": [{"event_key": "saint"}]}}
        result = module.allocate_alternates(days, {"2026-01-02": ("scene", "thematic")},
                                            {"saint": art}, {"scene": art})
        self.assertEqual(result["2026-01-01"], [None])


if __name__ == "__main__":
    unittest.main()
