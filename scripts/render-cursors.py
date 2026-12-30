#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Mori OS contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Renders Mori's cursor themes from the geometry in scripts/cursors/shapes.py.

    scripts/render-cursors.py [--out CURSORS] [--sheet SHEET.png] [--sizes 24,32,48,64]

Every shape is drawn as SVG at each nominal size, rasterised by librsvg, cropped
to the ink it actually laid down, and packed into an XCursor file - one file per
name, holding every size, so a caller asks for 48 and gets the 48 rather than a
stretched 24. Aliases are the same pixels under the name X11 has always used.

The output is committed, because a desktop should not need librsvg to install a
pointer; check-cursors.py re-reads what is here and says whether it is complete.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent / "cursors"))

import xcursor  # noqa: E402
from shapes import ALIASES, GRID, MARGIN, OUTLINE, SHAPES, Shape, Part  # noqa: E402

# The sizes the desktop asks for. The Settings slider runs 16 to 64 and the
# compositor multiplies it by the display's scale, so a 24 pointer on a 2x screen
# is a request for 48; 64 covers the larger end without a third of the file.
SIZES = (22, 24, 32, 48, 64)
# Around the ink, in units, so an outline is never cut by the crop.
PAD = 0.4

TONES = {
    # The light pointer is the desktop's own cream and pine ink; the dark one is
    # its ink and the light it writes on. Same shapes, same outline width, so
    # switching mode moves nothing on the screen.
    "Mori": {"fill": "#FCFBF8", "ink": "#24332F"},
    "Mori-dark": {"fill": "#1C211F", "ink": "#EAF0EC"},
}


def part_svg(part: Part, colour: str, expand: bool) -> str:
    """One path, either as the shape itself or as the outline grown around it."""
    width = part.width
    if expand:
        # The outline pass: fill and stroke in the ink, twice the stroke that
        # shows, which grows the silhouette by exactly that much.
        return ('<path d="%s" fill="%s" stroke="%s" stroke-width="%.2f" '
                'stroke-linejoin="round" stroke-linecap="round"/>'
                % (part.d, colour, colour, 2 * OUTLINE if width == 0 else width + 2 * OUTLINE))
    if width:
        return ('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" '
                'stroke-linejoin="round" stroke-linecap="round"/>' % (part.d, colour, width))
    if part.fill:
        return '<path d="%s" fill="%s"/>' % (part.d, colour)
    return ""


def svg(outline: list[Part], detail: list[Part], tone: dict[str, str]) -> str:
    body = "".join(part_svg(part, tone["ink"], True) for part in outline if part.d)
    body += "".join(part_svg(part, tone["fill"], False) for part in outline if part.d)
    body += "".join(part_svg(part, tone["ink"], False) for part in detail if part.d)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.2f %.2f" width="%d" height="%d">%s</svg>'
            % (GRID, GRID, GRID, GRID, body))


def rasterise(markup: str, pixels: int, into: Path) -> Image.Image:
    source = into.with_suffix(".svg")
    source.write_text(markup, encoding="utf-8")
    target = into.with_suffix(".png")
    subprocess.run(["rsvg-convert", "-w", str(pixels), "-h", str(pixels), "-o", str(target), str(source)],
                   check=True)
    with Image.open(target) as image:
        return image.convert("RGBA")


def pack(name: str, shape: Shape, tone: dict[str, str], work: Path) -> list[xcursor.Image]:
    """Every frame of every size of one cursor, cropped to its ink."""
    frames: list[xcursor.Image] = []
    drawn = [(shape.outline, shape.detail)] if shape.frames is None else shape.frames
    delay = 0 if shape.frames is None else shape.delay
    for size in SIZES:
        scale = size / 24.0
        canvas = int(round(GRID * scale))
        images = [rasterise(svg(outline, detail, tone), canvas, work / ("%s-%d-%d" % (name, size, index)))
                  for index, (outline, detail) in enumerate(drawn)]
        # One crop shared by every frame of a cursor, otherwise an animated pointer
        # shifts its picture between frames; the union of the ink, widened to the
        # hotspot so the tip that has to land on a pixel is never cut away.
        box = [canvas, canvas, 0, 0]
        for image in images:
            found = image.getbbox() or (0, 0, canvas, canvas)
            box = [min(box[0], found[0]), min(box[1], found[1]), max(box[2], found[2]), max(box[3], found[3])]
        pad = max(1, int(round(PAD * scale)))
        hot = (int(round(shape.hot[0] * scale)), int(round(shape.hot[1] * scale)))
        left = max(0, min(box[0] - pad, hot[0]))
        top = max(0, min(box[1] - pad, hot[1]))
        right = min(canvas, max(box[2] + pad, hot[0] + 1))
        bottom = min(canvas, max(box[3] + pad, hot[1] + 1))
        ink = (left, top, right, bottom)
        # The hotspot is in the same units as the drawing, so it moves with the
        # crop: the tip stays the tip at every size and in every frame.
        origin = (hot[0] - left, hot[1] - top)
        for image in images:
            cropped = image.crop(ink)
            frames.append(xcursor.Image(size, cropped.width, cropped.height, origin, delay,
                                        premultiply(cropped)))
    return frames


def premultiply(image: Image.Image) -> bytes:
    """RGBA to the ARGB32, premultiplied, that a cursor file stores.

    A cursor pixel is a native-endian uint32 holding 0xAARRGGBB, so on the wire
    the bytes come out blue, green, red, alpha - not the order PIL keeps them in.
    """
    rgba = np.asarray(image, dtype=np.uint16)
    alpha = rgba[..., 3:4]
    rgb = (rgba[..., :3] * alpha // 255).astype(np.uint8)
    bgra = np.concatenate([rgb, alpha.astype(np.uint8)], axis=2)[..., [2, 1, 0, 3]]
    return bgra.tobytes()


INDEX = """[Icon Theme]
Name={name}
Comment={comment}
Example=left_ptr
Inherits=Adwaita,Default,breeze_cursors,hicolor,Yaru,ubuntu-loved-cursors

[Cursor Theme]
Name={name}
Comment={comment}
Example=left_ptr
Size={sizes}
"""


def render(out: Path, work: Path) -> int:
    written = 0
    for tone, colours in TONES.items():
        directory = out / tone / "cursors"
        directory.mkdir(parents=True, exist_ok=True)
        (out / tone / "index.theme").write_text(
                INDEX.format(name=tone, comment="Mori OS pointer shapes, %s mode"
                             % ("dark" if tone.endswith("-dark") else "light"),
                             sizes=";".join(str(size) for size in SIZES)), encoding="utf-8")
        for name, shape in SHAPES.items():
            frames = pack(name, shape, colours, work)
            xcursor.write(frames, str(directory / name))
            written += 1
        for alias, target in ALIASES.items():
            if target not in SHAPES:
                raise SystemExit("alias %s names no shape" % alias)
            source = directory / target
            (directory / alias).write_bytes(source.read_bytes())
            written += 1
    return written


def to_pil(frame: xcursor.Image) -> Image.Image:
    """One stored image back to pixels, undoing the premultiplication."""
    argb = np.frombuffer(frame.pixels, dtype=np.uint8).reshape(frame.height, frame.width, 4)
    alpha = argb[:, :, 3:4].astype(np.uint16)
    divisor = np.maximum(alpha, 1)
    rgb = np.minimum(255, argb[:, :, :3].astype(np.uint16) * 255 // divisor)
    rgba = np.concatenate([rgb.astype(np.uint8), alpha.astype(np.uint8)], axis=2)
    rgba[alpha[..., 0] == 0] = 0
    return Image.fromarray(rgba, "RGBA")


def sheet(out: Path, target: Path) -> None:
    """Every cursor in both tones on one picture, so the set can be looked at
    rather than read. Each tone sits on the ground it is drawn over."""
    names = list(SHAPES)
    columns = 6
    cell = max(SIZES) + 20
    rows = (len(names) + columns - 1) // columns
    grounds = {"Mori": (236, 233, 226, 255), "Mori-dark": (26, 31, 29, 255)}
    page = Image.new("RGBA", (columns * cell, len(grounds) * (rows * cell + 8)), (128, 128, 128, 255))
    for band, tone in enumerate(grounds):
        block = Image.new("RGBA", (columns * cell, rows * cell), grounds[tone])
        for index, name in enumerate(names):
            frames = xcursor.read((out / tone / "cursors" / name).read_bytes())
            wanted = [f for f in frames if f.nominal == max(SIZES)] or frames[:1]
            tile = to_pil(wanted[0])
            x = max(0, (index % columns) * cell + (cell - tile.width) // 2)
            y = max(0, (index // columns) * cell + (cell - tile.height) // 2)
            block.alpha_composite(tile, dest=(x, y))
        page.alpha_composite(block, dest=(0, band * (rows * cell + 8)))
    target.parent.mkdir(parents=True, exist_ok=True)
    page.save(target)


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=root / "cursors")
    parser.add_argument("--sheet", type=Path)
    parser.add_argument("--sizes", type=str)
    args = parser.parse_args()
    if args.sizes:
        global SIZES
        SIZES = tuple(int(value) for value in args.sizes.split(","))
    work = Path(tempfile.mkdtemp(prefix="mori-cursors-"))
    written = render(args.out, work)
    print("%d cursor files under %s" % (written, args.out))
    if args.sheet:
        sheet(args.out, args.sheet)
        print("wrote %s" % args.sheet)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
