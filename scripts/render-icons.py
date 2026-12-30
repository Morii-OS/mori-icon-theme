#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Mori OS contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Writes Mori's icons from the geometry in scripts/icons/.

    scripts/render-icons.py [--out src] [--sheet /tmp/icons.png] [--check]

The icons are SVG, and they are committed, because the theme is installed as
data and nothing on an installed system should have to regenerate it. What is
not committed is the decision behind each one - which app gets which plate, why
a glyph is drawn the way it is - and that lives in scripts/icons/.

--check writes nothing and fails if a committed file no longer matches the
geometry that produces it, which is what keeps the two from drifting apart.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "icons"))

import objects  # noqa: E402
import plate  # noqa: E402
from glyphs import ICONS  # noqa: E402


def app_icons() -> list[tuple[str, plate.Icon]]:
    out = [("apps", plate.Icon(name=i.name, plate=i.plate, parts=plate.flatten(i.parts)))
           for i in ICONS]
    # The plate on its own, which is what the rest of the theme inherits an app
    # icon's silhouette from. It used to be a bitmap of itself.
    out.append(("apps", plate.Icon(name="cutefish-application-plate", plate="cream", parts=[])))
    return out


def object_icons() -> list[tuple[str, plate.Icon]]:
    """Devices, places and files: the same Icon type with no plate on it."""
    out = []
    for family in ("devices", "places", "mimetypes"):
        for name, parts in getattr(objects, family)():
            out.append((family, plate.Icon(name=name, plate="", parts=plate.flatten(parts))))
    return out


def every_icon() -> list[tuple[str, plate.Icon]]:
    return app_icons() + object_icons()


def paths(out: Path) -> list[tuple[Path, plate.Icon]]:
    return [(out / family / "scalable" / (icon.name + ".svg"), icon)
            for family, icon in every_icon()]


def render(out: Path, check: bool = False) -> tuple[int, int]:
    """Writes every icon, or compares them. Returns (written, differing)."""
    stale = 0
    for path, icon in paths(out):
        text = plate.svg(icon)
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                print("out of date: %s" % path)
                stale += 1
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return len(app_icons()) + len(object_icons()), stale


def sheet(out: Path, target: Path, pixels: int = 96) -> None:
    """Every icon on both desktop grounds, so the set can actually be looked at.

    PIL and librsvg are only needed to make a picture of the set, which is a thing a
    person does while choosing a glyph, not a thing CI has to do to prove the committed
    files are the files this script writes. So they are imported here rather than at the
    top of the module, and --check runs on a runner with neither installed.
    """
    from PIL import Image  # noqa: PLC0415

    grounds = {"light": (246, 244, 239, 255), "dark": (20, 24, 23, 255)}
    icons = every_icon()
    columns = 8
    rows = (len(icons) + columns - 1) // columns
    cell = pixels + 8
    page = Image.new("RGBA", (columns * cell, 2 * (rows * cell + 8) + 8), (128, 128, 128, 255))
    work = Path(tempfile.mkdtemp(prefix="mori-icons-"))
    for band, (ground, colour) in enumerate(grounds.items()):
        block = Image.new("RGBA", (columns * cell, rows * cell), colour)
        for index, (family, icon) in enumerate(icons):
            source = out / family / "scalable" / (icon.name + ".svg")
            png = work / ("%s-%s.png" % (family, icon.name))
            subprocess.run(["rsvg-convert", "-w", str(pixels), "-h", str(pixels),
                            "-o", str(png), str(source)], check=True)
            tile = Image.open(png).convert("RGBA")
            block.alpha_composite(tile, dest=(index % columns * cell + 4, index // columns * cell + 4))
        page.alpha_composite(block, dest=(0, band * (rows * cell + 8) + 8))
    target.parent.mkdir(parents=True, exist_ok=True)
    page.save(target)


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=root / "src")
    parser.add_argument("--sheet", type=Path)
    parser.add_argument("--check", action="store_true",
                        help="fail if a committed icon no longer matches its geometry")
    args = parser.parse_args()
    count, stale = render(args.out, args.check)
    if args.check:
        print("%d icons, %d not matching their geometry" % (count, stale))
        return 1 if stale else 0
    print("%d icons under %s" % (count, args.out))
    if args.sheet:
        sheet(args.out, args.sheet)
        print("wrote %s" % args.sheet)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
