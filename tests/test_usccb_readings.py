"""USCCB reference parsing without scripture text or network access."""
import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "custom_components/liturgical_calendar/usccb_readings.py"
spec = importlib.util.spec_from_file_location("usccb_readings", PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

PAGE = """
<li class="current"><time datetime="2026-12-27">December 27, 2026</time></li>
<h1>Daily Readings</h1><h2>The Holy Family of Jesus, Mary and Joseph</h2>
<h3>Reading 1</h3><p class="address"><a>Sirach 3:2-6, 12-14</a></p>
<p>Reading text is ignored.</p>
<h3>Responsorial Psalm</h3><p class="address"><a>Psalm 128</a></p>
<h3>Reading 2</h3><p class="address"><a>Colossians 3:12-21</a></p>
<h3>Alleluia</h3><p class="address">Colossians 3:15</p>
<h3>Gospel</h3><p class="address"><a>Luke 2:22-40</a></p>
"""

class USCCBTests(unittest.TestCase):
    def test_references_only(self):
        title, refs = module.parse_usccb_page(PAGE, "2026-12-27")
        self.assertIn("Holy Family", title)
        self.assertEqual(refs["gospel"], "Luke 2:22-40")
        self.assertEqual(len(refs), 4)

    def test_wrong_date_and_missing_gospel_rejected(self):
        self.assertIsNone(module.parse_usccb_page(PAGE, "2026-12-28"))
        self.assertIsNone(module.parse_usccb_page(PAGE.replace("<h3>Gospel</h3>", "<h3>Other</h3>"), "2026-12-27"))

    def test_multiple_mass_forms_are_not_guessed(self):
        page = PAGE + '<h3>Gospel</h3><p class="address">John 1:1-18</p>'
        self.assertIsNone(module.parse_usccb_page(page, "2026-12-27"))

if __name__ == "__main__":
    unittest.main()
