"""Validate packaged scene assets and their recorded provenance offline."""
import hashlib
import json
from pathlib import Path
import unittest
from urllib.parse import urlparse

COMPONENT = Path(__file__).resolve().parents[1] / 'custom_components/liturgical_calendar'


class SceneAssetTests(unittest.TestCase):
    def test_scene_assets_and_provenance(self):
        scenes = json.loads((COMPONENT / 'scenes.json').read_text())
        for key, scene in scenes.items():
            with self.subTest(scene=key):
                filename = scene['file']
                self.assertEqual(Path(filename).name, filename)
                asset = COMPONENT / 'www/art' / filename
                self.assertTrue(asset.is_file())
                self.assertEqual(hashlib.sha256(asset.read_bytes()).hexdigest(), scene['asset_sha256'])
                self.assertEqual(urlparse(scene['source']).scheme, 'https')
                self.assertTrue(scene['license'])
                self.assertTrue(scene['title'])
                self.assertGreater(scene['width'], 0)
                self.assertGreater(scene['height'], 0)
                self.assertTrue(scene['themes'])


if __name__ == '__main__':
    unittest.main()
