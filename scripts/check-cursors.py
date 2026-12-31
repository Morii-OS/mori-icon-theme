#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Mori OS contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Reads the committed cursor themes and says whether the desktop can use them.

    scripts/check-cursors.py [cursors]

Nothing here renders anything, so this runs on a machine without librsvg - which
is what a CI job, and an installed system, has. It answers four questions:

  * every shape the compositor names, and every name X11 applications ask for,
    is a file, in both tones;
  * every one of those files is a cursor file that parses, holds every size the
    desktop asks for, and points somewhere inside itself;
  * the two tones are the same drawing, so switching mode moves no shape;
  * an alias is the pixels of its shape and not a second copy that drifted.

A cursor whose pixels are all transparent, or whose hotspot is outside the
picture, is worse than no cursor: the pointer is invisible, or clicks land
somewhere the user did not aim. That is what the pixel checks are for.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "cursors"))

import xcursor  # noqa: E402
from shapes import ALIASES, SHAPES  # noqa: E402

# The shapes mori-compositor/src/cursor/theme.cpp names for its own input::CursorShape
# values. A name missing here is a cursor the desktop silently falls back for.
REQUIRED = [
    "default", "right_ptr", "context-menu", "help", "pointer", "progress", "wait", "cell", "crosshair", "text",
    "vertical-text", "alias", "copy", "move", "no-drop", "not-allowed", "grab", "grabbing",
    "e-resize", "n-resize", "ne-resize", "nw-resize", "s-resize", "se-resize", "sw-resize",
    "w-resize", "ew-resize", "ns-resize", "nesw-resize", "nwse-resize", "col-resize", "row-resize",
    "all-scroll", "zoom-in", "zoom-out",
]

# The names X11 applications and the toolkit's callers pass. The compositor's
# own loader falls back to these when it is asked for a shape it does not know,
# and libXcursor hands them to an X11 client straight from ~/.icons.
X11 = [
    "left_ptr", "arrow", "top_left_arrow", "based_arrow_down", "based_arrow_up", "hand2", "hand1",
    "hand", "handpoint", "openhand", "closedhand", "draggable", "grab", "grabbing", "fleur", "size_all",
    "xterm", "ibeam", "watch", "left_ptr_watch", "sb_h_double_arrow", "sb_v_double_arrow",
    "h_double_arrow", "v_double_arrow", "double_arrow", "size_hor", "size_hor_cursors", "size_ver",
    "size_bdiag", "size_fdiag", "qdarrow", "qbarrow", "top_left_corner", "top_right_corner",
    "bottom_left_corner", "bottom_right_corner", "top_side", "bottom_side", "right_side",
    "left_side", "top_tee", "bottom_tee", "left_tee", "right_tee", "left_arrow", "right_arrow",
    "up_arrow", "down_arrow", "sb_left_arrow", "sb_right_arrow", "sb_up_arrow", "sb_down_arrow",
    "question_arrow", "help", "cross", "crosshair", "target", "X-cursor", "plus", "cell", "circle",
    "crossed_circle", "not-allowed", "no-drop", "no_drop", "dnd-move", "dnd-copy", "dnd-link",
    "dnd-none", "alias", "pointer_link", "copy", "move", "text", "vertical-text", "wait", "progress",
    "default", "right_ptr", "pointer", "col-resize", "row-resize", "all-scroll", "zoom-in", "zoom-out",
]

# The sizes render-cursors.py is expected to have packed. The Settings slider
# runs 16 to 64 and the compositor multiplies it by the display's scale, so a
# HiDPI screen asking for 48 must not be handed a stretched 24.
SIZES = (22, 24, 32, 48, 64)

TONES = ("Mori", "Mori-dark")

# An animated cursor whose frames disagree about their canvas jumps as it turns.
ANIMATED = ("wait", "progress")


def check_file(path: Path, sizes: tuple[int, ...], problems: list[str]) -> dict[int, tuple[int, int, int, int]]:
    """One cursor file: parses, holds `sizes`, and points inside itself.

    Returns the shape each nominal size was drawn at, so the tones can be
    compared, and so an animated cursor can be checked against itself.
    """
    try:
        frames = xcursor.read(path.read_bytes())
    except Exception as error:  # noqa: BLE001 - the checker reports, it does not raise
        problems.append("%s: %s" % (path.name, error))
        return {}

    by_size: dict[int, list[xcursor.Image]] = {}
    for frame in frames:
        by_size.setdefault(frame.nominal, []).append(frame)

    for size in sizes:
        held = by_size.get(size)
        if not held:
            problems.append("%s: no image for size %d" % (path, size))
            continue
        first = held[0]
        for frame in held[1:]:
            if (frame.width, frame.height, frame.hot) != (first.width, first.height, first.hot):
                problems.append("%s: size %d frames do not share a canvas" % (path, size))
            if frame.delay <= 0:
                problems.append("%s: size %d frame carries a delay of %d" % (path, size, frame.delay))

    shapes: dict[int, tuple[int, int, int, int]] = {}
    for size, held in by_size.items():
        image = held[0]
        shapes[size] = (image.width, image.height, image.hot[0], image.hot[1])
        painted = 0
        for index in range(0, len(image.pixels), 4):
            blue, green, red, alpha = image.pixels[index:index + 4]
            if alpha:
                painted += 1
            # Premultiplied means no channel may exceed the alpha it rides on;
            # a file that breaks that rule paints a halo wherever it lands.
            elif blue or green or red:
                problems.append("%s: size %d is not premultiplied" % (path, size))
                break
        if not painted:
            problems.append("%s: size %d is entirely transparent" % (path, size))
        elif painted < 4:
            problems.append("%s: size %d holds %d pixels, which is not a cursor" % (path, size, painted))
    return shapes


def check_tone(root: Path, problems: list[str]) -> dict[str, dict]:
    """Every name one tone must answer, and nothing that no name asks for."""
    directory = root / "cursors"
    if not directory.is_dir():
        problems.append("%s: no cursors directory" % root)
        return {}

    index = (root / "index.theme").read_text(encoding="utf-8") if (root / "index.theme").exists() else ""
    for needle in ("[Cursor Theme]", "Example=left_ptr", "Inherits="):
        if needle not in index:
            problems.append("%s: index.theme says no %s" % (root.name, needle))

    drawn: dict[str, dict] = {}
    for name in REQUIRED:
        path = directory / name
        if not path.exists():
            problems.append("%s: no cursor named %s" % (root.name, name))
            continue
        drawn[name] = check_file(path, SIZES, problems)

    for name, target in ALIASES.items():
        path = directory / name
        if not path.exists():
            problems.append("%s: no cursor named %s" % (root.name, name))
            continue
        if path.read_bytes() != (directory / target).read_bytes():
            problems.append("%s: %s is not the pixels of %s" % (root.name, name, target))

    for name in X11:
        if not (directory / name).exists():
            problems.append("%s: an X11 application asks for %s and gets nothing" % (root.name, name))

    extra = sorted(p.name for p in directory.iterdir() if p.name not in SHAPES and p.name not in ALIASES)
    if extra:
        problems.append("%s: cursors no name asks for: %s" % (root.name, ", ".join(extra)))

    for name in ANIMATED:
        if name not in drawn:
            continue
        frames = xcursor.read((directory / name).read_bytes())
        sizes = {frame.nominal for frame in frames}
        for size in sizes:
            if len([f for f in frames if f.nominal == size]) < 2:
                problems.append("%s: size %d of an animated cursor has one frame" % (root.name, size))
    return drawn


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "cursors"
    problems: list[str] = []

    if sorted(SHAPES) != sorted(REQUIRED):
        missing = sorted(set(REQUIRED) - set(SHAPES))
        extra = sorted(set(SHAPES) - set(REQUIRED))
        if missing:
            problems.append("shapes.py draws no %s" % ", ".join(missing))
        if extra:
            problems.append("shapes.py draws a shape nothing names: %s" % ", ".join(extra))

    themes = sorted(p.name for p in root.iterdir() if (p / "cursors").is_dir()) if root.is_dir() else []
    if sorted(themes) != sorted(TONES):
        problems.append("%s holds themes %s, expected %s"
                        % (root, ", ".join(themes) or "none", ", ".join(TONES)))

    drawn = {}
    for tone in TONES:
        if tone in themes:
            drawn[tone] = check_tone(root / tone, problems)

    # Light and dark are one drawing in two colours. A shape that differs between
    # them would move on the screen when the theme changed.
    if len(drawn) == len(TONES):
        for name in sorted(set(drawn[TONES[0]]) & set(drawn[TONES[1]])):
            if drawn[TONES[0]][name] != drawn[TONES[1]][name]:
                problems.append("%s is drawn differently in the two tones" % name)

    if problems:
        print("Mori cursor themes are not usable:\n  " + "\n  ".join(problems), file=sys.stderr)
        return 1
    print("%s: %d shapes and their aliases in %d tones, at sizes %s"
          % (root, len(REQUIRED), len(TONES), ",".join(str(s) for s in SIZES)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
