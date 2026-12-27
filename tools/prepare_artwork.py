"""Rebuild attributed artwork from pinned public sources. Requires Pillow.

Existing legacy entries retain their original matte treatment. New paintings
preserve their complete image unless remove_matte is explicitly enabled.
"""
from collections import deque
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1] / "custom_components/liturgical_calendar"


def prepare(raw, remove_matte=False):
    image = ImageOps.exif_transpose(Image.open(BytesIO(raw))).convert("RGBA")
    if remove_matte:
        pixels = image.load()
        width, height = image.size
        def matte(x, y):
            r, g, b, _ = pixels[x, y]
            return (max(r, g, b) < 22 or min(r, g, b) > 246) and max(r, g, b) - min(r, g, b) < 12
        queue = deque((x, y) for x in range(width) for y in (0, height - 1))
        queue.extend((x, y) for y in range(height) for x in (0, width - 1))
        seen = set()
        while queue:
            x, y = queue.popleft()
            if (x, y) in seen or not (0 <= x < width and 0 <= y < height):
                continue
            seen.add((x, y))
            if not matte(x, y):
                continue
            pixels[x, y] = (0, 0, 0, 0)
            queue.extend(((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if image.getbbox():
            image = image.crop(image.getbbox())
    image.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
    return image


if __name__ == "__main__":
    catalog = json.loads((ROOT / "artwork.json").read_text())
    done = set()
    for art in catalog.values():
        name = art["file"]
        if name in done:
            continue
        dest = ROOT / "www/art" / name
        if not art.get("source_sha256"):
            if not dest.exists() or sha256(dest.read_bytes()).hexdigest() != art.get("asset_sha256"):
                raise ValueError(f"Bundled image checksum mismatch: {name}")
            print(f"Verified bundled image: {name}")
        else:
            url = art.get("download_url", art["original_url"])
            with urlopen(Request(url, headers={"User-Agent": "LiturgicalCalendarHA/0.1"}), timeout=60) as response:
                raw = response.read()
            if sha256(raw).hexdigest() != art["source_sha256"]:
                raise ValueError(f"Source changed: {art['source']}")
            if art.get("crop"):
                image = ImageOps.exif_transpose(Image.open(BytesIO(raw))).convert("RGBA")
                image = image.crop(tuple(art["crop"]))
                image.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
            else:
                image = prepare(raw, remove_matte=art.get("remove_matte", True))
            image.save(dest, "WEBP", quality=90, method=6)
        done.add(name)
