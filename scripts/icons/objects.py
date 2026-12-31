# SPDX-FileCopyrightText: 2026 Mori OS contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Folders, machines and files: the icons that are not tiles.

Application icons are a mark on a plate. Everything else the desktop shows is
the thing itself - a folder, a disk, a sheet of paper - so those icons carry no
plate and take their own colours instead. The colours are the ones the theme
already uses, flattened: the folder is the blue it has always been, a sheet is
paper with ink rules on it, a machine is slate with paper details, and every
object is drawn with rounded corners at the one radius the tiles use.

Nothing here is a gradient or a photograph. An icon that is three paths and four
colours can be re-coloured by the theme, scaled to 512 px without softening, and
checked by a script - which is exactly what the versions it replaces could not
be, since each of them was a bitmap pasted into an SVG.
"""

from __future__ import annotations

from plate import PALETTE, Part, arc, circle, gear, poly, rect, shape, shift, stroke

# The whole vocabulary of colours a plate-free icon is allowed to use.
INK = "#24332F"        # the line every object is drawn with
MIST = "#788B95"       # a line with no body behind it: it has to read on both grounds
PAPER = "#F2EFE6"      # a sheet, a label, a light face
SLATE = PALETTE["slate"]      # metal: disks, cards, bodies
STEEL = shift(PALETTE["slate"], 0.10)      # the face of a body that catches the light
BLUE = "#3D9BE9"       # the theme's folder
BLUE_D = "#2C7BBF"     # the back panel of a folder, and its shadow

# The accents, lifted out of the tile palette rather than kept as colours of their
# own: a folder, a camera and a disk should be the same amber, moss and berry the
# tiles are cut from, or the desktop reads as two sets that were never designed
# together. They are lifted because an object has no plate to stand a glyph on - it
# has to be seen on the desktop's own light ground and its dark one at once, which
# is a different job from carrying a mark on a tile, and check-icons.py measures it
# that way.
AMBER = shift(PALETTE["amber"], 0.26)
MOSS = shift(PALETTE["moss"], 0.26)
BERRY = shift(PALETTE["berry"], 0.26)
CLAY = shift(PALETTE["clay"], 0.24)
PLUM = shift(PALETTE["plum"], 0.28)
AZURE = shift(PALETTE["azure"], 0.28)
PINE = shift(PALETTE["pine"], 0.28)

# A sheet of paper, one corner turned down. Every mimetype icon is this shape.
SHEET = ("M 18 6 H 38 L 50 18 V 54 A 4 4 0 0 1 46 58 H 18 A 4 4 0 0 1 14 54 V 10 "
         "A 4 4 0 0 1 18 6 Z")
FOLD = "M 38 6 L 38 14 A 4 4 0 0 0 42 18 H 50 Z"


def sheet(*mark) -> list[Part]:
    """A sheet with something on it: the base every file type shares."""
    out = [shape(SHEET, 0, PAPER), shape(SHEET, 2.4, INK), shape(FOLD, 0, "#DCD7C9"),
           shape(FOLD, 2.4, INK)]
    out.extend(p for m in mark for p in (m if isinstance(m, (list, tuple)) else [m]))
    return out


def folder(open_back: bool = False, *mark) -> list[Part]:
    """The theme's folder: a back panel with a tab, a front panel in front of it."""
    if open_back:
        back = ("M 8 16 H 22 L 27 22 H 52 A 3 3 0 0 1 55 25 V 30 H 5 V 19 A 3 3 0 0 1 8 16 Z")
        front = "M 5 30 H 55 L 49 52 A 4 4 0 0 1 45 55 H 15 A 4 4 0 0 1 11 52 Z"
    else:
        back = ("M 8 14 H 22 L 27 20 H 52 A 4 4 0 0 1 56 24 V 30 H 4 V 18 A 4 4 0 0 1 8 14 Z")
        front = "M 4 26 H 56 A 3 3 0 0 1 59 29 V 50 A 4 4 0 0 1 55 54 H 9 A 4 4 0 0 1 5 50 V 29 " \
                "A 3 3 0 0 1 4 26 Z"
    out = [shape(back, 0, BLUE_D), shape(front, 0, BLUE), shape(front, 2.4, INK)]
    out.extend(p for m in mark for p in (m if isinstance(m, (list, tuple)) else [m]))
    return out


# ------------------------------------------------------------------- devices

def devices() -> list:
    """Machines: slate bodies, paper details, one ink line round each."""
    return [
        # A hard disk: a case, the platter seen through its lid, the read lamp.
        ("drive-harddisk", [
            shape(rect(9, 20, 46, 24, 5), 0, SLATE),
            shape(rect(9, 20, 46, 24, 5), 2.6, INK),
            shape(circle((32, 32), 7.5), 0, PAPER),
            shape(circle((32, 32), 2.6), 0, SLATE),
            shape(circle((48, 26), 2.2), 0, PAPER),
            stroke([(15, 39), (24, 39)], 2.4, PAPER)]),

        # A sound card: the board, three jacks, the edge connector.
        ("audio-card", [
            shape(rect(8, 18, 48, 22, 4), 0, SLATE),
            shape(rect(8, 18, 48, 22, 4), 2.6, INK),
            [shape(circle((18, 29), 4), 0, PAPER), shape(circle((30, 29), 4), 0, PAPER),
             shape(circle((42, 29), 4), 0, PAPER)],
            stroke([(12, 46), (52, 46)], 3.4, INK)]),

        # Headphones: the band, and the two cups it holds apart.
        ("audio-headphones", [
            shape(arc((32, 36), 18, 180, 360), 4.4, MIST),
            shape(rect(10, 34, 12, 20, 5), 0, SLATE),
            shape(rect(42, 34, 12, 20, 5), 0, SLATE),
            shape(rect(13, 37, 6, 14, 3), 0, PAPER),
            shape(rect(45, 37, 6, 14, 3), 0, PAPER)]),

        # A microphone: a capsule in a cradle on a foot.
        ("audio-input-microphone", [
            shape(rect(26, 8, 12, 24, 6), 0, SLATE),
            shape(rect(26, 8, 12, 24, 6), 2.6, INK),
            stroke([(20, 26), (20, 34), (32, 42), (44, 34), (44, 26)], 3.0, MIST),
            stroke([(32, 42), (32, 50)], 3.0, MIST),
            stroke([(23, 52), (41, 52)], 3.4, MIST)]),

        # Bluetooth: the rune, on the badge it is always shown on.
        ("bluetooth", [
            shape(rect(10, 10, 44, 44, 12), 0, SLATE),
            shape(rect(10, 10, 44, 44, 12), 2.6, INK),
            stroke([(25, 24), (39, 35), (32, 42), (32, 20), (39, 27), (25, 38)], 3.0, PAPER)]),

        # A still camera: a body, a lens, and the bump of the wind-up.
        ("camera-photo", [
            shape(rect(7, 20, 50, 30, 6), 0, SLATE),
            shape(rect(23, 13, 13, 8, 3), 0, SLATE),
            shape(rect(7, 20, 50, 30, 6), 2.6, INK),
            shape(circle((32, 35), 9), 0, PAPER),
            shape(circle((32, 35), 4.4), 0, SLATE),
            shape(circle((49, 27), 2.2), 0, PAPER)]),

        # A video camera: the body, the lens, and the hood on the side.
        ("camera-video", [
            shape(rect(6, 22, 34, 24, 5), 0, SLATE),
            shape(rect(6, 22, 34, 24, 5), 2.6, INK),
            shape(poly([(42, 26), (56, 19), (56, 49), (42, 42)]), 0, SLATE),
            shape(poly([(42, 26), (56, 19), (56, 49), (42, 42)]), 2.6, INK),
            shape(circle((20, 34), 7), 0, PAPER),
            shape(circle((20, 34), 3), 0, SLATE)]),

        # A gamepad: two grips, a cross, and two buttons.
        ("input-gaming", [
            shape("M 18 22 H 46 A 10 10 0 0 1 56 32 L 52 46 A 6 6 0 0 1 41 46 L 38 38 H 26 "
                  "L 23 46 A 6 6 0 0 1 12 46 L 8 32 A 10 10 0 0 1 18 22 Z", 0, SLATE),
            shape("M 18 22 H 46 A 10 10 0 0 1 56 32 L 52 46 A 6 6 0 0 1 41 46 L 38 38 H 26 "
                  "L 23 46 A 6 6 0 0 1 12 46 L 8 32 A 10 10 0 0 1 18 22 Z", 2.6, INK),
            stroke([(18, 28), (18, 36)], 3.0, PAPER),
            stroke([(14, 32), (22, 32)], 3.0, PAPER),
            [shape(circle((42, 30), 2.4), 0, PAPER), shape(circle((48, 35), 2.4), 0, PAPER)]]),

        # A mouse: the shell, the split, the wheel.
        ("input-mouse", [
            shape(rect(19, 8, 26, 48, 13), 0, SLATE),
            shape(rect(19, 8, 26, 48, 13), 2.6, INK),
            stroke([(32, 8), (32, 20)], 2.6, INK),
            shape(rect(30, 14, 4, 11, 2), 0, PAPER)]),

        # A modem: a box, four lamps, and the aerial it talks through.
        ("network-modem", [
            shape(rect(8, 32, 48, 18, 5), 0, SLATE),
            shape(rect(8, 32, 48, 18, 5), 2.6, INK),
            [shape(circle((16, 41), 2.2), 0, PAPER), shape(circle((24, 41), 2.2), 0, PAPER),
             shape(circle((32, 41), 2.2), 0, PAPER), shape(circle((40, 41), 2.2), 0, PAPER)],
            stroke([(46, 32), (46, 14)], 3.0, INK),
            shape(circle((46, 12), 3), 2.6, INK)]),

        # A shared folder on another machine: a server, and the tree above it.
        ("network_fs", [
            shape(rect(8, 38, 48, 16, 4), 0, SLATE),
            shape(rect(8, 38, 48, 16, 4), 2.6, INK),
            stroke([(14, 46), (26, 46)], 2.6, PAPER),
            stroke([(32, 19), (32, 26), (24, 26), (16, 24)], 2.4, MIST),
            stroke([(32, 26), (40, 26), (48, 24)], 2.4, MIST),
            shape(circle((32, 14), 5), 0, SLATE),
            shape(circle((16, 28), 5), 0, SLATE),
            shape(circle((48, 28), 5), 0, SLATE)]),

        # Wireless: the dot it starts from and the two waves it sends.
        ("network-wireless", [
            shape(circle((32, 48), 4), 0, MIST),
            shape(arc((32, 48), 13, 215, 325), 3.4, MIST),
            shape(arc((32, 48), 24, 220, 320), 3.4, MIST),
            shape(arc((32, 48), 35, 225, 315), 3.4, MIST)]),

        # A printer: paper in, a body, paper out.
        ("printer", [
            shape(rect(17, 6, 30, 14, 3), 0, PAPER),
            shape(rect(17, 6, 30, 14, 3), 2.6, INK),
            shape(rect(8, 22, 48, 22, 5), 0, SLATE),
            shape(rect(8, 22, 48, 22, 5), 2.6, INK),
            shape(rect(17, 40, 30, 16, 3), 0, PAPER),
            shape(rect(17, 40, 30, 16, 3), 2.6, INK),
            shape(circle((49, 28), 2.2), 0, PAPER)]),

        # A drawing tablet: the board, the active area, the pen across it.
        ("tablet", [
            shape(rect(7, 12, 40, 40, 5), 0, SLATE),
            shape(rect(7, 12, 40, 40, 5), 2.6, INK),
            shape(rect(13, 18, 28, 28, 3), 2.4, PAPER),
            shape(poly([(50, 14), (54, 18), (44, 44), (40, 42)]), 0, PAPER),
            shape(poly([(50, 14), (54, 18), (44, 44), (40, 42)]), 2.6, INK),
            stroke([(42, 43), (40, 47)], 2.6, INK)]),
    ]


# -------------------------------------------------------------------- places

def places() -> list:
    """Folders and bins: the places a file manager shows in its sidebar."""
    return [
        # The home folder: the theme's folder, with a house on it.
        ("user-home", folder(False,
            [shape("M 32 30 L 43 40 H 39 V 49 H 25 V 40 H 21 Z", 2.6, INK),
             shape(rect(29, 42, 6, 7, 1.5), 0, PAPER)])),

        # The desktop: the same folder with the screen it stands for.
        ("user-desktop", folder(False,
            [shape(rect(23, 30, 18, 13, 2.5), 2.6, INK),
             stroke([(32, 43), (32, 47)], 2.6, INK),
             stroke([(27, 48), (37, 48)], 2.6, INK)])),

        # An open folder: the front panel tipped forward, so the back shows.
        ("folder-open", folder(True)),

        # A trash bin, empty: a body with ribs and a lid lying beside it.
        ("user-trash", [
            shape("M 18 20 H 46 L 43 54 A 3 3 0 0 1 40 56 H 24 A 3 3 0 0 1 21 54 Z", 0, SLATE),
            shape("M 18 20 H 46 L 43 54 A 3 3 0 0 1 40 56 H 24 A 3 3 0 0 1 21 54 Z", 2.6, INK),
            shape(rect(14, 13, 36, 6, 3), 0, SLATE),
            shape(rect(14, 13, 36, 6, 3), 2.6, INK),
            stroke([(28, 27), (27, 50)], 2.4, PAPER),
            stroke([(36, 27), (37, 50)], 2.4, PAPER)]),

        # The same bin full: the ribs are replaced by what is in it.
        ("user-trash-full", [
            shape("M 18 20 H 46 L 43 54 A 3 3 0 0 1 40 56 H 24 A 3 3 0 0 1 21 54 Z", 0, SLATE),
            shape("M 18 20 H 46 L 43 54 A 3 3 0 0 1 40 56 H 24 A 3 3 0 0 1 21 54 Z", 2.6, INK),
            shape(rect(14, 13, 36, 6, 3), 0, SLATE),
            shape(rect(14, 13, 36, 6, 3), 2.6, INK),
            shape(rect(22, 26, 20, 12, 2.5), 0, PAPER),
            shape(rect(26, 34, 16, 12, 2.5), 0, "#DCD7C9"),
            shape(rect(22, 26, 20, 12, 2.5), 2.4, INK),
            shape(rect(26, 34, 16, 12, 2.5), 2.4, INK)]),

        # A server: three boxes stacked, each with its own lamp.
        ("network-server", [
            shape(rect(9, 12, 46, 13, 3), 0, SLATE),
            shape(rect(9, 27, 46, 13, 3), 0, SLATE),
            shape(rect(9, 42, 46, 13, 3), 0, SLATE),
            shape(rect(9, 12, 46, 43, 3), 2.6, INK),
            stroke([(9, 25), (55, 25)], 2.6, INK),
            stroke([(9, 40), (55, 40)], 2.6, INK),
            [shape(circle((17, 18.5), 2), 0, PAPER), shape(circle((17, 33.5), 2), 0, PAPER),
             shape(circle((17, 48.5), 2), 0, PAPER)]]),
    ]


# ---------------------------------------------------------------- mimetypes

def _badge(colour: str) -> list:
    """The coloured tab every file type puts on its sheet."""
    return [shape(rect(14, 40, 36, 16, 5), 0, colour),
            shape(rect(14, 40, 36, 16, 5), 2.4, INK)]


def _picture() -> list:
    return [shape(circle((24, 45), 2.6), 0, PAPER),
            stroke([(18, 52), (27, 44), (34, 50), (39, 45), (46, 52)], 2.6, PAPER)]


def _box() -> list:
    return [stroke([(23, 45), (32, 41), (41, 45), (32, 49), (23, 45)], 2.6, PAPER),
            stroke([(23, 45), (23, 52), (32, 56), (41, 52), (41, 45)], 2.6, PAPER),
            stroke([(32, 49), (32, 56)], 2.6, PAPER)]


def _cog() -> list:
    return [shape(gear((32, 48), 7.5, 6), 2.6, PAPER),
            shape(circle((32, 48), 2.4), 2.4, PAPER)]


def _lines() -> list:
    return [stroke([(21, 44), (43, 44)], 2.6, PAPER),
            stroke([(21, 49), (38, 49)], 2.6, PAPER),
            stroke([(21, 54), (43, 54)], 2.6, PAPER)]


def _mark() -> list:
    return [stroke([(26, 42), (26, 54)], 2.6, PAPER),
            stroke([(38, 42), (38, 54)], 2.6, PAPER),
            stroke([(20, 47), (44, 47)], 2.6, PAPER)]


def _arrow() -> list:
    """Something coming down into something else: an update."""
    return [stroke([(32, 41), (32, 51)], 2.8, PAPER),
            stroke([(27, 46), (32, 51), (37, 46)], 2.8, PAPER),
            stroke([(22, 54), (42, 54)], 2.8, PAPER)]


def _plus() -> list:
    return [stroke([(32, 43), (32, 55)], 3.0, PAPER),
            stroke([(26, 49), (38, 49)], 3.0, PAPER)]


def _globe() -> list:
    return [shape(circle((32, 48), 7), 2.6, PAPER),
            shape("M 32 41 C 28 44 28 52 32 55 C 36 52 36 44 32 41 Z", 2.2, PAPER),
            stroke([(25, 48), (39, 48)], 2.2, PAPER)]


def _keyboard() -> list:
    return [shape(rect(21, 43, 22, 11, 2.5), 2.4, PAPER),
            [shape(circle((26, 48), 1.4), 0, PAPER), shape(circle((32, 48), 1.4), 0, PAPER),
             shape(circle((38, 48), 1.4), 0, PAPER)]]


def _play() -> list:
    return [stroke([(29, 43), (39, 48), (29, 53), (29, 43)], 4.0, PAPER)]


# What each file type is drawn as. The mark says what kind of thing the file is;
# the badge colour says which family it belongs to, so a folder of updates is
# not mistaken at a glance for a folder of pictures. A name that shares a mark
# with its neighbours - the six image formats - still differs by its badge,
# because a theme cannot spell an extension out without a font to spell it with.
MIME_TYPES = {
    "application-image-bmp": (BERRY, _picture),
    "application-image-gif": (MOSS, _picture),
    "application-image-ico": (PLUM, _picture),
    "application-image-jpg": (AMBER, _picture),
    "application-image-tga": (CLAY, _picture),
    "application-image-tiff": (AZURE, _picture),
    "application-software": (MOSS, _box),
    "application-x-alpm-package": (MOSS, _box),
    "application-executable": (SLATE, _cog),
    "system-component-addon": (BERRY, _plus),
    "system-component-application": (MOSS, _box),
    "system-component-codecs": (PLUM, _play),
    "system-component-driver": (SLATE, _cog),
    "system-component-input-sources": (AMBER, _keyboard),
    "system-component-language": (AZURE, _globe),
    "system-component-os-updates": (PINE, _arrow),
    "system-component-runtime": (SLATE, _cog),
    "text-x-makefile": (CLAY, _lines),
    "x-office-calendar": (AMBER, _mark),
}


def mimetypes() -> list:
    """Files: one sheet, one badge, one mark - and the name says which of each."""
    return [(name, sheet(_badge(colour), mark())) for name, (colour, mark) in MIME_TYPES.items()]
