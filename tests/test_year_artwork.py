"""Offline checks against complete civil-year calendar snapshots."""
import gzip
import importlib
import json
from pathlib import Path
import sys
import types
import unittest

ROOT = Path(__file__).resolve().parents[1]
pkg = types.ModuleType("litcal_v1")
pkg.__path__ = [str(ROOT / "custom_components/liturgical_calendar")]
sys.modules[pkg.__name__] = pkg
api = importlib.import_module("litcal_v1.api")
selection = importlib.import_module("litcal_v1.artwork_selection")
coverage = importlib.import_module("litcal_v1.calendar_coverage")
presentation = importlib.import_module("litcal_v1.presentation")


class YearArtworkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = ROOT / "custom_components/liturgical_calendar"
        cls.exact, cls.scenes = selection.load_artwork(cls.root)

    def test_years_have_unique_allocations(self):
        for year in (2026, 2028):
            with self.subTest(year=year):
                with gzip.open(ROOT / f"tests/fixtures/us-{year}.json.gz", "rt") as f:
                    days = api.parse_calendar(json.load(f), year)
                self.assertFalse(coverage.missing_dates(days, year))
                assigned = selection.allocate(days, self.exact, self.scenes)
                self.assertEqual(len(assigned), len(days))
                identities = {selection._identity(selection.artwork_for(day, assigned, self.exact, self.scenes))
                              for day in days}
                self.assertEqual(len(identities), len(days))

    def test_stephen_and_presentation(self):
        self.assertIn("Rembrandt", self.exact["StStephenProtomartyr"]["artist"])
        p = presentation.presentation(dict(event_key="Christmas", name="Christmas", grade=7, season_label="Christmas"))
        self.assertEqual(p["display_title"], "Nativity of the Lord")
        self.assertEqual(p["display_subtitle"], "Christmas")

    def test_season_and_weekday_preferences(self):
        self.assertEqual(selection._preferences(dict(event_key="LentFriday", season="LENT", grade=0))[0], "penitence")
        self.assertEqual(selection._preferences(dict(event_key="OrdWeekday1Friday", season="ORDINARY_TIME", grade=0))[0], "cross")

    def test_reviewed_scene_priority(self):
        event = dict(event_key="TestDay", season="LENT", grade=0)
        plain = dict(themes=["penitence"])
        curated = dict(themes=["penitence"], curated=True)
        prefs = selection._preferences(event)
        self.assertGreater(selection._scene_score(event, curated, prefs),
                           selection._scene_score(event, plain, prefs))
        self.assertEqual(selection._scene_score(event, curated, ["nativity"]), 0)

    def test_explicit_event_match_without_theme(self):
        event = dict(event_key="TestDay")
        art = dict(themes=[], event_keys=["TestDay"])
        self.assertGreater(selection._scene_score(event, art, ["christ"]), 0)

    def test_insufficient_art_never_repeats(self):
        days = {str(i): dict(event_key="Day"+str(i), season="ORDINARY_TIME", grade=0) for i in range(3)}
        scenes = {"a": dict(title="A", artist="Artist", file="a.webp", themes=["christ"])}
        self.assertEqual(len(selection.allocate(days, {}, scenes)), 1)

    def test_assets_exist(self):
        for art in [*self.exact.values(), *self.scenes.values()]:
            with self.subTest(file=art["file"]):
                self.assertTrue((self.root / "www/art" / art["file"]).is_file())
                self.assertTrue(art.get("source", "").startswith("https://"))
