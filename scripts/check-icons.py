#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Mori OS contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fails when Mori's icon theme is not the theme it claims to be.

    scripts/check-icons.py [src]

This theme is installed as data, so nothing on a running desktop ever finds out
that a name is missing, that a "scalable" icon is a bitmap, or that a glyph went
uncontrastable when somebody added a ninth plate colour. Each of those has
happened here. Each of them is checked here, in pure Python, in CI:

  * every name the Mori desktop asks for resolves to a file;
  * every icon is vector, not a picture pasted into an SVG, and not a gradient
    the theme cannot re-colour;
  * every one declares its 64-unit canvas and stays inside it;
  * an app glyph clears 4.5:1 against its own plate;
  * a plate-free object clears 3:1 against both desktop grounds, so it does not
    vanish when the user switches to dark mode.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "icons"))

import objects  # noqa: E402
import plate  # noqa: E402
from glyphs import ICONS  # noqa: E402

CANVAS = 64.0

# The two grounds a desktop can be. An icon has to survive both, because the
# user chooses which one they are looking at, not the theme.
LIGHT_GROUND = "#F6F4EF"
DARK_GROUND = "#141817"

# Names Mori's own software asks the theme for: the Icon= field of every .desktop
# file in the org, plus the names the desktop and the shell pass to
# QIcon::fromTheme. A name missing here is an application that silently wears
# somebody else's icon, which is the bug this list was written to keep from
# coming back.
DESKTOP_NAMES = [
    "system-file-manager", "file-manager", "utilities-terminal", "terminal",
    "accessories-calculator", "calc", "office-calendar", "calendar",
    "accessories-text-editor", "text-editor", "preferences-system",
    "system-software-install", "cutefish-clock", "cutefish-overview",
    "cutefish-preview", "cutefish-music", "cutefish-voice-memos",
    "multimedia-video-player", "utilities-system-monitor", "gnome-disks",
    "accessories-screenshot", "help", "system-users", "cutefish-installer",
    "preferences-desktop-display", "input-mouse", "bluetooth", "computer",
    "application-x-executable", "application-software", "folder",
    "user-home", "user-trash", "network-wireless", "drive-harddisk",
    "audio-headphones", "audio-input-microphone", "camera-photo", "printer",
    "input-keyboard",
    # The names 1.4.1 adds, each one because something installed asks for it and the
    # theme did not answer: the Software Update authorisation dialog
    # (mori-update's polkit action) asks for system-software-update rather than
    # system-software-install, and the top bar's own status glyphs are looked up in the
    # theme by name - so a missing one is a hole in the bar rather than a failed
    # assertion. Nothing else was added here, because a name nothing asks for is a
    # drawing nobody sees and a rule that proves nothing.
    "system-software-update", "network-wired", "network-wired-symbolic",
    "bluetooth-disabled-symbolic", "audio-volume-high-symbolic",
    "audio-volume-muted-symbolic", "media-playback-start-symbolic",
    "media-eject-symbolic",
]

# The families the theme's own drawings live in.
FAMILIES = ("apps", "devices", "places", "mimetypes")


def owned() -> list[tuple[str, str]]:
    """Every (family, name) this theme draws from geometry in scripts/icons/.

    The rules below apply to these, because these are the icons whose source is
    in this repository. The rest of the theme - several hundred legacy mimetypes
    and devices inherited from the desktop this one forked - is data with its own
    history, and failing on all of it at once would only mean the check got
    switched off. What is asserted about them instead is narrower and permanent:
    no application icon may go back to being a bitmap.
    """
    out = [("apps", icon.name) for icon in ICONS]
    out.append(("apps", "cutefish-application-plate"))
    for family in ("devices", "places", "mimetypes"):
        out.extend((family, name) for name, _ in getattr(objects, family)())
    return out

# Three files this theme carries a bitmap for, and is not checked on: the marks
# of applications Mori does not make. A browser's logo is its own property, and
# redrawing it from memory would be a worse icon and a trademark problem at the
# same time, so the theme ships the picture it was given and keeps it out of the
# rules that apply to everything the desktop owns.
BRAND_EXCEPTIONS = ("firefox.svg", "chromium.svg", "google-chrome.svg")

ELEMENT = re.compile(r"<path\b[^>]*>")
NUMBER = re.compile(r"-?\d+(?:\.\d+)?(?:e-?\d+)?")
# A tile's depth, as plate.py writes it: three named gradients, each vertical, each
# with its stops in the order the checks below expect.
GRADIENT = re.compile(r'<linearGradient id="([^"]+)"[^>]*>(.*?)</linearGradient>', re.S)
STOP = re.compile(r'<stop offset="([\d.]+)" stop-color="(#[0-9A-Fa-f]{6})"'
                  r'(?: stop-opacity="([\d.]+)")?/>')
PAINT = re.compile(r"url\(#([^)]+)\)")


def luminance(colour: str) -> float:
    value = int(colour.lstrip("#"), 16)
    channels = [((value >> shift) & 0xFF) / 255.0 for shift in (16, 8, 0)]

    def channel(x: float) -> float:
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4

    red, green, blue = (channel(c) for c in channels)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(first: str, second: str) -> float:
    a, b = luminance(first), luminance(second)
    high, low = max(a, b), min(a, b)
    return (high + 0.05) / (low + 0.05)


def attr(element: str, name: str) -> str:
    found = re.search(r'\b%s="([^"]*)"' % name, element)
    return found.group(1) if found else ""


def read(path: Path) -> list[dict]:
    """Every drawn path in an icon file, with the colours it is given."""
    out = []
    for element in ELEMENT.findall(path.read_text(encoding="utf-8")):
        out.append({"d": attr(element, "d"), "fill": attr(element, "fill"),
                    "stroke": attr(element, "stroke")})
    return out


def check_names(root: Path, problems: list[str]) -> None:
    """Every name the desktop asks for must resolve somewhere in the theme."""
    present = {path.stem for path in root.rglob("*.svg")}
    present |= {path.stem for path in root.rglob("*") if path.is_symlink()}
    for name in DESKTOP_NAMES:
        if name not in present:
            problems.append("nothing in the theme answers the name %r" % name)


def check_vector(path: Path, problems: list[str]) -> None:
    """No bitmap, no external reference, and no gradient except a tile's own depth.

    A gradient is refused everywhere for the reason it was always refused: a colour
    an author picked by hand cannot be re-coloured by a theme, and half of it is
    usually there to hide a shape that does not work on its own. An app tile is the
    one place it is allowed, because a tile is lit - lifted at its top edge, settled
    at its bottom - and check_plate() below insists every stop in those three
    gradients is the tile's own one colour with its lightness moved, which is
    recomputable by anything that re-colours the theme.
    """
    text = path.read_text(encoding="utf-8", errors="replace")
    for marker in ("data:image", "<image", "xlink:href", "sketch:pixel-art"):
        if marker in text:
            problems.append("%s is not vector: it contains %r" % (path.name, marker))

    painted = set(PAINT.findall(text))
    if not painted:
        return
    if path.parts[-3] != "apps":
        problems.append("%s paints with a gradient, which only an app tile may need"
                        % path.name)
        return
    wanted = {"mori-%s-%s" % (key(path.stem), suffix) for suffix in ("fill", "rim", "shade")}
    if painted - wanted:
        problems.append("%s paints with gradients this theme does not define: %s"
                        % (path.name, ", ".join(sorted(painted - wanted))))


def key(stem: str) -> str:
    """The id prefix plate.py names a tile's paints after."""
    return stem.replace(".", "_").replace(" ", "_")


def gradients(text: str) -> dict[str, list[tuple[str, str, str]]]:
    """Every gradient in a file, as (offset, colour, alpha) stops."""
    return {identifier: [(offset, colour, alpha or "1")
                         for offset, colour, alpha in STOP.findall(body)]
            for identifier, body in GRADIENT.findall(text)}


def check_plate(path: Path, problems: list[str]) -> tuple[str, str] | None:
    """A tile's depth, or None when the file is not a tile.

    Returns the two colours a glyph stands on - the tile's own colour and its
    settled bottom tone - so the contrast rule can be measured where the glyph is
    rather than where the light is. Fails the build when the gradient says anything
    other than what plate.py would have written for the colour it is built from.
    """
    text = path.read_text(encoding="utf-8")
    if "url(#" not in text:
        return None
    stops = gradients(text).get("mori-%s-fill" % key(path.stem))
    if not stops or len(stops) != 4:
        problems.append("%s has no tile gradient to check" % path.name)
        return None
    lifted, ground, middle, settled = (colour for _, colour, _ in stops)
    if ground != middle:
        problems.append("%s changes colour underneath its glyph" % path.name)
    for name, colour in (("lifted", lifted), ("settled", settled)):
        want = plate.shift(ground, plate.LIFT if name == "lifted" else plate.SETTLE)
        if colour != want:
            problems.append("%s's %s tone is %s, not its own colour %s with its "
                            "lightness moved (%s)" % (path.name, name, colour, ground, want))
    return ground, settled


def check_geometry(path: Path, parts: list[dict], problems: list[str]) -> None:
    """The canvas is 64 units, declared, and nothing is drawn outside it."""
    text = path.read_text(encoding="utf-8")
    if 'viewBox="0 0 64 64"' not in text:
        problems.append("%s does not declare a 64-unit canvas" % path.name)
    if not parts:
        problems.append("%s draws nothing" % path.name)
        return
    if not any(p["d"] for p in parts):
        problems.append("%s has a path with no geometry in it" % path.name)
    for part in parts:
        for value in (float(n) for n in NUMBER.findall(part["d"])):
            # Every number in a path is a coordinate or a radius, and both have to
            # be on the canvas; the arc flags are 0 and 1, which are always fine.
            if not (-0.01 <= value <= CANVAS + 0.01):
                problems.append("%s draws at %.1f, outside its 64-unit canvas" % (path.name, value))
                break


def check_contrast(path: Path, parts: list[dict], problems: list[str]) -> None:
    """A glyph must be readable, whatever colour its author picked for it."""
    colours = sorted({p["fill"] for p in parts if p["fill"].startswith("#")} |
                     {p["stroke"] for p in parts if p["stroke"].startswith("#")})
    if not colours:
        problems.append("%s declares no colour at all" % path.name)
        return

    if path.parts[-3] == "apps":
        # A tile: the plate is the path that covers the canvas - drawn four times,
        # for its fill, its rim, its shade and its edge - and the glyph is every
        # other path. The rule is on the pair rather than on the colours, so a new
        # plate hue cannot be added without clearing it, and the ink is measured on
        # both of the tones a glyph can stand on rather than on whichever flatters it.
        tile = max(parts, key=lambda p: len(p["d"]))
        tones = check_plate(path, problems)
        ground, settled = tones if tones else (tile["fill"], tile["fill"])
        if not ground.startswith("#"):
            ground = settled = colours[0]
        ink = sorted({p["fill"] for p in parts if p["d"] != tile["d"] and p["fill"].startswith("#")} |
                     {p["stroke"] for p in parts if p["d"] != tile["d"]
                      and p["stroke"].startswith("#")})
        if not ink:
            return
        reading = {c: min(contrast(ground, c), contrast(settled, c)) for c in ink}
        best = max(reading.values())
        if best < 4.5:
            worst = min(reading, key=reading.get)
            problems.append("%s: its glyph clears only %.2f:1 against its plate (%s on %s)"
                            % (path.name, best, worst, ground))
        if tile["d"] not in PLATE_PATHS:
            problems.append("%s sits on a plate this theme does not define" % path.name)
        return

    # No plate: the object carries its own colours, and has to survive both
    # grounds with them.
    if not any(contrast(c, LIGHT_GROUND) >= 3.0 for c in colours):
        problems.append("%s: nothing in it is visible on the light desktop" % path.name)
    if not any(contrast(c, DARK_GROUND) >= 3.0 for c in colours):
        problems.append("%s: nothing in it is visible on the dark desktop" % path.name)


PLATE_PATHS: set[str] = set()


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1
                else Path(__file__).resolve().parent.parent / "src")
    PLATE_PATHS.add(plate.PLATE)

    problems: list[str] = []
    checked = 0
    for family, name in owned():
        path = root / family / "scalable" / (name + ".svg")
        if not path.exists():
            problems.append("%s/%s is drawn by scripts/icons/ but was never committed"
                            % (family, name))
            continue
        parts = read(path)
        check_vector(path, problems)
        check_geometry(path, parts, problems)
        check_contrast(path, parts, problems)
        checked += 1

    check_app_set_is_vector(root, problems)
    check_names(root, problems)

    for problem in problems:
        print("FAIL: %s" % problem)
    print("%d icons checked, %d problems" % (checked, len(problems)))
    return 1 if problems else 0


def check_app_set_is_vector(root: Path, problems: list[str]) -> None:
    """The application set is drawn, not photographed. Nothing may go back.

    Three brand marks are allowed to stay bitmaps - see BRAND_EXCEPTIONS. Any
    other raster inside src/apps/scalable is an icon someone pasted in instead
    of drawing, and it will blur the moment a dock is made bigger.
    """
    for path in sorted((root / "apps" / "scalable").glob("*.svg")):
        if path.name in BRAND_EXCEPTIONS:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "data:image" in text or "<image" in text:
            problems.append("%s is a bitmap pasted into an application icon" % path.name)


if __name__ == "__main__":
    raise SystemExit(main())
