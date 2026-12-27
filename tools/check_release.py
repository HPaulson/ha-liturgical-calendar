"""Check the public integration package without network access."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components/liturgical_calendar"


def main() -> None:
    manifest = json.loads((COMPONENT / "manifest.json").read_text())
    assert manifest["domain"] == COMPONENT.name
    assert re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"])
    assert manifest["config_flow"] is True
    assert (ROOT / "hacs.json").is_file()
    for name in ("__init__.py", "api.py", "config_flow.py", "sensor.py", "calendar.py",
                 "www/liturgical-calendar-card.js", "www/swipe-navigation.js"):
        assert (COMPONENT / name).is_file(), name
    icon = (COMPONENT / "brand/icon.png").read_bytes()
    assert icon[:8] == b"\x89PNG\r\n\x1a\n"
    assert struct.unpack(">II", icon[16:24]) == (256, 256)
    assets = set()
    for catalog in ("artwork.json", "scenes.json"):
        for key, art in json.loads((COMPONENT / catalog).read_text()).items():
            filename = art["file"]
            assert Path(filename).name == filename, (catalog, key)
            assert all(art.get(k) for k in ("title", "artist", "source", "license")), (catalog, key)
            assert art["source"].startswith("https://"), (catalog, key)
            path = COMPONENT / "www/art" / filename
            assert hashlib.sha256(path.read_bytes()).hexdigest() == art["asset_sha256"], filename
            assets.add(filename)
    assert assets == {p.name for p in (COMPONENT / "www/art").iterdir()}, "Uncatalogued artwork"
    for page in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        for target in re.findall(r"\]\(([^)]+)\)", page.read_text()):
            if target.startswith(("https:", "http:", "mailto:", "#")):
                continue
            assert (page.parent / target.split("#", 1)[0]).exists(), (page, target)
    version = manifest["version"]
    assert f"## {version}" in (ROOT / "CHANGELOG.md").read_text()
    assert (COMPONENT / "const.py").read_text().count(f"?v={version}") == 2
    print(f"Release {version}: brand, {len(assets)} artwork files, links and resource versions verified")


if __name__ == "__main__":
    main()
