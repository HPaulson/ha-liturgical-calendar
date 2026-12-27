"""Check the bundled artwork catalog without network access."""
import json
from pathlib import Path
import unittest
from urllib.parse import urlparse

COMPONENT = Path(__file__).resolve().parents[1] / "custom_components/liturgical_calendar"


class ArtworkTests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads((COMPONENT / "artwork.json").read_text())

    def test_files_and_attribution(self):
        for key, art in self.catalog.items():
            with self.subTest(key=key):
                self.assertEqual(Path(art["file"]).name, art["file"])
                self.assertTrue((COMPONENT / "www/art" / art["file"]).is_file())
                self.assertGreater(art["width"], 0)
                self.assertGreater(art["height"], 0)
                self.assertTrue(art["title"])
                self.assertEqual(urlparse(art["source"]).scheme, "https")

    def test_reviewed_traditional_works(self):
        expected = {
            "HolyFamily": "Jean Bourdichon",
            "StStephenProtomartyr": "Rembrandt",
            "Transfiguration": "Raphael",
            "Pentecost": "El Greco",
            "StThomasAp": "Caravaggio",
        }
        for key, artist in expected.items():
            with self.subTest(key=key):
                self.assertIn(artist, self.catalog[key]["artist"])
                self.assertIn("commons.wikimedia.org", self.catalog[key]["source"])

    def test_recorded_crops_have_positive_area(self):
        for key, art in self.catalog.items():
            if "crop" in art:
                with self.subTest(key=key):
                    left, top, right, bottom = art["crop"]
                    self.assertTrue(0 <= left < right and 0 <= top < bottom)

    def test_exact_api_keys_for_special_celebrations(self):
        for key in ("StStephenProtomartyr", "GoodFri", "Presentation",
                    "Assumption", "StJohnEvangelist"):
            self.assertIn(key, self.catalog)
        self.assertIn("CHRISTMAS", self.catalog)


if __name__ == "__main__":
    unittest.main()
