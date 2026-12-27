"""Exercise the US readings sources without network access."""
import asyncio
import importlib
import importlib.util
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

base = Path(__file__).resolve().parents[1] / "custom_components/liturgical_calendar"
package = types.ModuleType("litcal_readings_test")
package.__path__ = [str(base)]
sys.modules[package.__name__] = package
if importlib.util.find_spec("aiohttp") is None:
    fake = types.ModuleType("aiohttp")
    fake.ClientError = type("ClientError", (Exception,), {})
    with patch.dict(sys.modules, {"aiohttp": fake}):
        readings = importlib.import_module("litcal_readings_test.us_readings")
else:
    readings = importlib.import_module("litcal_readings_test.us_readings")

PAGE = '''
<li class="current"><time datetime="2026-12-27">December 27</time></li>
<h1>Daily Readings</h1><h2>The Holy Family of Jesus, Mary and Joseph</h2>
<h3>Reading 1</h3><p class="address">Sirach 3:2-6, 12-14</p>
<h3>Gospel</h3><p class="address">Luke 2:22-40</p>
'''

class Response:
    def __init__(self, data): self.data = data
    async def __aenter__(self): return self
    async def __aexit__(self, *args): return False
    def raise_for_status(self): pass
    async def text(self): return self.data
    async def json(self, **kwargs): return self.data

class Session:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.urls = []
    def get(self, url, **kwargs):
        self.urls.append(url)
        return Response(next(self.responses))

class SourceTests(unittest.TestCase):
    def test_official_page_preferred_for_matching_day(self):
        session = Session([PAGE])
        result = asyncio.run(readings.async_readings(session, "2026-12-27",
                             "Holy Family of Jesus, Mary and Joseph"))
        self.assertEqual(result["gospel"], "Luke 2:22-40")
        self.assertIn("bible.usccb.org", result["readings_source"])
        self.assertEqual(len(session.urls), 1)

    def test_wrong_feast_never_used(self):
        session = Session([PAGE, {"date":"2026-12-27", "celebration":{"name":"Another feast"}}])
        result = asyncio.run(readings.async_readings(session, "2026-12-27", "Saint Stephen"))
        self.assertIsNone(result)
        self.assertEqual(len(session.urls), 2)

    def test_fallback_requires_matching_date_and_name(self):
        session = Session(["unavailable",
            {"date":"2026-12-27", "celebration":{"name":"Holy Family"}},
            {"date":"2026-12-27", "readings":{"firstReading":"Sirach 3", "gospel":"Luke 2"}}])
        result = asyncio.run(readings.async_readings(session, "2026-12-27",
                             "Holy Family of Jesus, Mary and Joseph"))
        self.assertEqual(result["readings"]["first_reading"], "Sirach 3")
        self.assertIn("catholic-readings-api", result["readings_source"])

    def test_mismatched_fallback_date_rejected(self):
        session = Session(["unavailable",
            {"date":"2026-12-27", "celebration":{"name":"Holy Family"}},
            {"date":"2026-12-28", "readings":{"firstReading":"Sirach 3", "gospel":"Luke 2"}}])
        self.assertIsNone(asyncio.run(readings.async_readings(session, "2026-12-27", "Holy Family")))

if __name__ == "__main__":
    unittest.main()
