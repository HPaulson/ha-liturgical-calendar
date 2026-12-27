"""Build a clean source archive for a GitHub release.

Usage: python3 tools/build_release.py --output /path/to/release.zip
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from check_release import COMPONENT, ROOT, main as check_release

PUBLIC_ROOTS = (
    "custom_components", "docs", "examples", "tests", "tools", ".github",
    "README.md", "CHANGELOG.md", "CONTRIBUTING.md", "LICENSE", "hacs.json", ".gitignore",
)


def public_files():
    for name in PUBLIC_ROOTS:
        root = ROOT / name
        paths = sorted(root.rglob("*")) if root.is_dir() else [root]
        for path in paths:
            rel = path.relative_to(ROOT)
            if any(part in {"__pycache__", ".DS_Store", ".pytest_cache", ".venv"} for part in rel.parts):
                continue
            if path.is_symlink():
                raise ValueError(f"Symlink in release: {rel}")
            if path.name == ".env" or path.suffix.lower() in {".pem", ".key", ".bak"}:
                raise ValueError(f"Private file in release: {rel}")
            if path.is_file() and path.suffix not in {".pyc", ".pyo"}:
                yield path, rel


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    check_release()
    version = json.loads((COMPONENT / "manifest.json").read_text())["version"]
    with ZipFile(args.output, "w", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for path, rel in public_files():
            info = ZipInfo(f"ha-liturgical-calendar-{version}/{rel.as_posix()}", (2026, 12, 26, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())
    print(f"{args.output}  sha256={hashlib.sha256(args.output.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
