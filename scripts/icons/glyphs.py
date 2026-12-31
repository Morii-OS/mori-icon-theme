# SPDX-FileCopyrightText: 2026 Mori OS contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The glyphs Mori's desktop is known by.

Every entry is one icon: the name software asks for, the plate it sits on, and
the marks drawn on that plate. The names matter as much as the drawing - a glyph
no software names is a picture nobody sees, and a name the theme does not answer
falls back to whatever else is installed, which is how Files, Terminal,
Calculator and Calendar ended up on a Mori desktop wearing somebody else's icon.

Two kinds of name appear here. The first is what Mori's own .desktop files and
its settings pages ask for; those are the icons a user of this desktop actually
looks at. The second is the freedesktop names other software asks for, kept so
that installing Mori's theme does not leave holes in somebody else's launcher.
Where both name the same application - terminal, files, calculator, calendar,
the text editor, the user pages - one glyph is drawn once and given both names,
so the same app cannot appear twice in a launcher looking like two apps.

All coordinates are on the 64-unit canvas plate.py defines and stay inside the
safe square 14..50, so a row of tiles carries one weight and one margin.
"""

from __future__ import annotations

from plate import Icon, arc, circle, gear, rect, shape, stroke

ICONS: list[Icon] = []
BY_NAME: dict[str, Icon] = {}


def add(name: str, plate: str, *parts) -> Icon:
    """Collects an icon's parts, however they are grouped.

    A glyph that repeats - six keys, four windows - is written as a list of
    parts so the repetition is visible in the source, and the grouping has no
    meaning once the icon is drawn. So it is flattened away here.
    """
    def flatten(items):
        for item in items:
            if isinstance(item, (list, tuple)):
                yield from flatten(item)
            else:
                yield item

    icon = Icon(name=name, plate=plate, parts=list(flatten(parts)))
    ICONS.append(icon)
    BY_NAME[name] = icon
    return icon


def alias(name: str, of: str, plate: str | None = None) -> None:
    """The same glyph under another name, optionally on another plate."""
    source = BY_NAME[of]
    icon = Icon(name=name, plate=plate or source.plate, parts=source.parts)
    ICONS.append(icon)
    BY_NAME[name] = icon


# ---------------------------------------------------------------- Mori's apps

# Files: a folder with two cards in it, their tops above the rim. The reference
# sheet shows exactly that - a folder is a thing that holds papers, and a folder
# drawn on its own says "directory" where the tile says "the place your files
# live". The cards are filled and the folder is ringed, so the rim reads across
# them and they sit inside it rather than in front of it.
add("system-file-manager", "amber",
    [shape(rect(20, 15, 17, 11, 2.2), 0),
     shape(rect(30, 17, 17, 10, 2.2), 0),
     shape("M 17 24 H 26 L 30 29 H 47 A 3 3 0 0 1 50 32 V 45 A 3 3 0 0 1 47 48 H 17 "
           "A 3 3 0 0 1 14 45 V 27 A 3 3 0 0 1 17 24 Z", 3.0)])
alias("file-manager", "system-file-manager")

# Terminal: a window with a prompt in it. The prompt is the whole idea.
add("utilities-terminal", "ink",
    [shape(rect(14, 17, 36, 30, 5), 3.0),
     stroke([(20, 25), (25, 30), (20, 35)], 3.0),
     stroke([(28, 37), (36, 37)], 3.0)])
alias("terminal", "utilities-terminal")

# Calculator: a body, a screen across the top, and the keypad the reference sheet
# shows - three columns, three rows of round keys, and the last one wide, because
# the key that finishes a sum is the one thing on a calculator nobody mistakes.
# The wide key is filled solid while the rest are dots, which is how the tile says
# "that one is different" without bringing in a second colour the plate cannot
# explain.
add("accessories-calculator", "azure",
    [shape(rect(17, 14, 30, 36, 5), 3.0),
     shape(rect(22, 19, 20, 7, 2.5), 2.4),
     [shape(circle((24, 32), 1.9), 0), shape(circle((32, 32), 1.9), 0),
      shape(circle((40, 32), 1.9), 0),
      shape(circle((24, 39), 1.9), 0), shape(circle((32, 39), 1.9), 0),
      shape(circle((40, 39), 1.9), 0),
      shape(circle((24, 45.5), 1.9), 0), shape(circle((32, 45.5), 1.9), 0)],
     shape(rect(36.5, 43.2, 8.5, 4.6, 2.3), 0)])
alias("calc", "accessories-calculator")

# Calendar: a page, the rings it hangs from, a header band across the top and the
# one day that is today. The reference sheet's calendar is a page with a coloured
# strip and a number on it; the strip and the rings are the parts that read at bar
# size, so those are taken. The number is not: "17" drawn as geometry is mush at
# 22 px and a lie at every other size, because the date changes - the filled square
# says "today" instead, which is the same job and stays legible.
add("office-calendar", "clay",
    [shape(rect(14, 18, 36, 30, 5), 3.0),
     shape(rect(15.6, 19.6, 32.8, 7.5, 2.2), 0),
     stroke([(23, 14), (23, 21)], 3.0),
     stroke([(41, 14), (41, 21)], 3.0),
     shape(rect(26, 33, 12, 10, 2.5), 0)])
alias("calendar", "office-calendar")

# Settings: two gears, one large and one caught on its teeth, on the metal plate the
# reference sheet puts them on. This tile used to be three sliders, on the argument
# that a gear says "machine" while the app is the values you get to move - and that
# was a better icon than the one it replaces only until `applications-system`, the
# freedesktop name for the same application, was drawing a gear on a second plate.
# One application cannot wear two tiles in one launcher, and of the two the sheet
# decides it: cogs, silver, one dark ink. The sliders are not lost - they are what
# the settings pages themselves are, and they are where a person meets them.
add("preferences-system", "silver",
    [shape(gear((28, 28), 13), 3.0),
     shape(circle((28, 28), 4.4), 2.6),
     shape(gear((42.5, 42.5), 7.5, 6), 2.8),
     shape(circle((42.5, 42.5), 2.4), 2.2)])
alias("applications-system", "preferences-system")

# Software install: an open box with something going down into it.
add("system-software-install", "moss",
    [shape("M 14 34 V 44 A 3 3 0 0 0 17 47 H 47 A 3 3 0 0 0 50 44 V 34", 3.0),
     stroke([(32, 15), (32, 36)], 3.0),
     stroke([(24, 28), (32, 36), (40, 28)], 3.0)])

# Software Update: the cycle the machine goes through when it takes a new release, an
# arrow that comes round on itself and stops short of closing. The name is not
# system-software-install: Mori's installer puts a package in, its updater takes a
# release, and the authorisation dialog for the updater asks for this name, so the two
# programs would otherwise be told apart only by the words next to them.
add("system-software-update", "plum",
    [shape(arc((32, 33), 14, 10, 300), 3.0),
     stroke([(31.8, 21.3), (39.0, 20.9), (35.8, 14.4)], 3.0)])

# Clock: a face, four marks where the hours that matter fall, and two hands set to
# ten past ten as every clock picture is. The marks are the reference sheet's dial
# read at the size a bar uses: twelve of them are a texture at 22 px, four still
# say "a clock face" and leave the hands the only moving-looking thing on the tile.
add("cutefish-clock", "plum",
    [shape(circle((32, 32), 18), 3.0),
     [stroke([(32, 18), (32, 21)], 2.4), stroke([(46, 32), (43, 32)], 2.4),
      stroke([(32, 46), (32, 43)], 2.4), stroke([(18, 32), (21, 32)], 2.4)],
     stroke([(32, 32), (25, 26)], 3.0),
     stroke([(32, 32), (41, 25)], 3.0)])

# Text editor: a page with a corner turned and two lines on it.
add("accessories-text-editor", "slate",
    [shape("M 18 14 H 38 L 50 26 V 47 A 3 3 0 0 1 47 50 H 18 A 3 3 0 0 1 15 47 V 17 "
           "A 3 3 0 0 1 18 14 Z", 3.0),
     stroke([(38, 14), (38, 26), (50, 26)], 3.0),
     stroke([(22, 34), (43, 34)], 2.6),
     stroke([(22, 41), (43, 41)], 2.6)])
alias("text-editor", "accessories-text-editor")

# Screenshot: the four corners a viewfinder shows, and the thing in the middle.
add("accessories-screenshot", "ink",
    [stroke([(14, 23), (14, 17), (20, 17)], 3.0),
     stroke([(44, 17), (50, 17), (50, 23)], 3.0),
     stroke([(50, 41), (50, 47), (44, 47)], 3.0),
     stroke([(20, 47), (14, 47), (14, 41)], 3.0),
     shape(circle((32, 32), 7.5), 3.0)])

# Overview: the windows on a workspace, none of them quite the same height.
add("cutefish-overview", "pine",
    [shape(rect(15, 15, 15, 13, 3), 0), shape(rect(34, 15, 15, 20, 3), 0),
     shape(rect(15, 33, 15, 16, 3), 0), shape(rect(34, 40, 15, 9, 3), 0)])

# Preview: an eye, which is what looking at a file without opening it is.
add("cutefish-preview", "moss",
    [shape("M 14 32 C 20 21 44 21 50 32 C 44 43 20 43 14 32 Z", 3.0),
     shape(circle((32, 32), 6), 0)])

# Video: a triangle drawn as one thick round-joined stroke, so its corners are
# round the way every other corner in this set is and the play mark still
# reads as one solid shape at 16 px.
add("multimedia-video-player", "clay",
    stroke([(26, 22), (44, 32), (26, 42), (26, 22)], 7.0))

# System monitor: a heartbeat inside a window.
add("utilities-system-monitor", "pine",
    [shape(rect(14, 17, 36, 30, 5), 3.0),
     stroke([(19, 36), (25, 36), (29, 25), (35, 41), (39, 32), (45, 32)], 2.8)])

# Disks: a platter seen from above its edge, and the spindle across it.
add("gnome-disks", "slate",
    [shape("M 14 24 C 14 19 50 19 50 24 C 50 29 14 29 14 24 V 40 C 14 45 50 45 50 40 V 24", 3.0),
     stroke([(20, 33), (44, 33)], 2.6)])

# Music: a quaver, its head filled and its flag a single turn.
add("cutefish-music", "plum",
    [shape(circle((25, 42), 6), 0),
     stroke([(31, 42), (31, 17)], 3.0),
     stroke([(31, 17), (44, 21), (44, 29)], 3.0)])

# Voice memos: a microphone and the level bars either side of it.
add("cutefish-voice-memos", "berry",
    [shape(rect(27, 14, 10, 20, 5), 3.0),
     stroke([(21, 30), (21, 36), (32, 43), (43, 36), (43, 30)], 3.0),
     stroke([(32, 43), (32, 48)], 3.0)])

# Help: a circle and the question inside it.
add("help", "amber",
    [shape(circle((32, 32), 18), 3.0),
     shape("M 26 26 A 6 6 0 1 1 32 34 V 38", 3.0),
     shape(circle((32, 44), 2.1), 0)])

# Users: a head and the shoulders under it.
add("system-users", "azure",
    [shape(circle((32, 24), 7.5), 3.0),
     stroke([(17, 47), (19, 40), (25, 36), (39, 36), (45, 40), (47, 47)], 3.0)])
alias("cs-user", "system-users")
alias("userinfo", "system-users")

# Display: a screen and the stand it sits on.
add("preferences-desktop-display", "ink",
    [shape(rect(13, 15, 38, 26, 4), 3.0),
     stroke([(32, 41), (32, 47)], 3.0),
     stroke([(23, 48), (41, 48)], 3.0)])

# Mouse: a body, the line down its middle, and the wheel on it.
add("input-mouse", "plum",
    [shape(rect(21, 14, 22, 36, 11), 3.0),
     stroke([(32, 14), (32, 24)], 3.0),
     shape(rect(30, 19, 4, 8, 2), 2.4)])

# Installer: a disc, its hole and the mark at its top.
add("cutefish-installer", "moss",
    [shape(circle((32, 32), 18), 3.0),
     shape(circle((32, 32), 5), 3.0),
     stroke([(32, 14), (32, 20)], 3.0)])

# Fonts: an A and the size it is set in.
add("fonts", "berry",
    [stroke([(17, 46), (29, 16)], 3.0),
     stroke([(29, 16), (41, 46)], 3.0),
     stroke([(22, 36), (36, 36)], 3.0),
     stroke([(44, 30), (50, 30)], 2.6),
     stroke([(47, 27), (47, 33)], 2.6)])

# Icon theme: four tiles, two square-cornered and two round, which is what an
# icon theme is - the same subject, drawn more than one way.
add("icontheme", "slate",
    [shape(rect(14, 14, 16, 16, 4), 0), shape(rect(34, 14, 16, 16, 8), 0),
     shape(rect(14, 34, 16, 16, 8), 0), shape(rect(34, 34, 16, 16, 4), 0)])

# Cursor style: the pointer, and a second smaller one behind it - a choice of
# pointers, rather than a pointer with a line through it.
add("cursortheme", "azure",
    [shape("M 18 14 L 18 44 L 25 36 L 30 49 L 35 47 L 30 34 L 39 33 Z", 0),
     shape("M 43 20 L 43 34 L 47 29 L 50 36 L 52 35 L 50 28 L 54 28 Z", 0, "#FCFBF8")])

# Wallpaper: a frame, the picture in it, and the sun in the corner.
add("wallpaper", "pine",
    [shape(rect(13, 16, 38, 32, 5), 3.0),
     shape(circle((24, 26), 3.4), 0),
     stroke([(16, 44), (27, 32), (36, 41), (42, 35), (48, 41)], 2.8)])

# ------------------------------------------------------------ other names the
# ------------------------------------------------------------- desktop can ask

# Camera: a body, a lens, and the wind-up bump on top.
add("accessories-camera", "slate",
    [shape(rect(13, 22, 38, 24, 5), 3.0),
     shape(rect(25, 17, 11, 6, 2.5), 3.0),
     shape(circle((32, 34), 7), 3.0),
     shape(circle((45, 28), 1.9), 0)])

# Document viewer: a book, both pages, and the fold between them.
add("accessories-document-viewer", "moss",
    [shape("M 32 19 C 27 15 20 15 15 17 V 46 C 20 44 27 44 32 48 C 37 44 44 44 49 46 "
           "V 17 C 44 15 37 15 32 19 Z", 3.0),
     stroke([(32, 19), (32, 48)], 2.6)])

# System cleaner: a sparkle, which is what "clean" has meant on a screen for
# thirty years, and a smaller one beside it.
add("accessories-system-cleaner", "pine",
    [shape("M 34 14 C 36 24 40 28 50 30 C 40 32 36 36 34 46 C 32 36 28 32 18 30 "
           "C 28 28 32 24 34 14 Z", 0),
     shape("M 20 38 C 21 42 22 43 26 44 C 22 45 21 46 20 50 C 19 46 18 45 14 44 "
           "C 18 43 19 42 20 38 Z", 0)])

# Bluetooth: the rune, which is the only mark anyone recognises for it.
add("bluetooth", "azure",
    stroke([(25, 22), (39, 33), (32, 40), (32, 16), (39, 23), (25, 34)], 3.0))

# A tablet: the board and the pen lying across it.
add("input-tablet", "slate",
    [shape(rect(13, 17, 30, 30, 4), 3.0),
     stroke([(47, 19), (37, 46)], 3.0),
     stroke([(37, 46), (34, 44)], 3.0)])

# A workgroup: three machines, and the links between them.
add("network-workgroup", "azure",
    [shape(circle((32, 17), 6), 3.0),
     shape(circle((18, 44), 6), 3.0),
     shape(circle((46, 44), 6), 3.0),
     stroke([(28, 22), (22, 39)], 2.6),
     stroke([(36, 22), (42, 39)], 2.6),
     stroke([(24, 44), (40, 44)], 2.6)])

# Colour: three drops on a ring - the set, not one colour.
add("preferences-color", "berry",
    [shape(circle((32, 32), 17), 3.0),
     [shape(circle((32, 22), 3.6), 0), shape(circle((24, 38), 3.6), 0),
      shape(circle((40, 38), 3.6), 0)]])

# Keyboard: a board, a row of keys, and the space bar.
add("preferences-desktop-keyboard", "slate",
    [shape(rect(12, 22, 40, 20, 4), 3.0),
     [shape(circle((19, 29), 1.8), 0), shape(circle((26, 29), 1.8), 0),
      shape(circle((33, 29), 1.8), 0), shape(circle((40, 29), 1.8), 0),
      shape(circle((46, 29), 1.8), 0)],
     shape(rect(23, 35, 18, 4, 2), 0)])

# Locale: a globe - a circle, the meridian, and the equator.
add("preferences-desktop-locale", "moss",
    [shape(circle((32, 32), 17), 3.0),
     shape("M 32 15 C 25 22 25 42 32 49 C 39 42 39 22 32 15 Z", 2.6),
     stroke([(15, 32), (49, 32)], 2.6)])

# Notifications: a bell, its base, and the tongue under it.
add("preferences-desktop-notification", "amber",
    [shape("M 22 41 C 22 27 26 21 32 21 C 38 21 42 27 42 41", 3.0),
     stroke([(17, 45), (47, 45)], 3.0),
     shape(circle((32, 18), 2.2), 0),
     shape(arc((32, 48), 4.5, 20, 160), 2.6)])

# Screensaver: a crescent and the one star still up with it.
add("preferences-desktop-screensaver", "plum",
    [shape("M 39 15 A 17 17 0 1 0 39 49 A 12 12 0 1 1 39 15 Z", 3.0),
     shape("M 47 17 C 48 21 49 22 53 23 C 49 24 48 25 47 29 C 46 25 45 24 41 23 "
           "C 45 22 46 21 47 17 Z", 0)])

# The settings search: a glass, and nothing else - the sliders are on the
# category icon, and a search field does not need to repeat them.
add("preferences-system-search", "pine",
    [shape(circle((28, 28), 11), 3.2),
     stroke([(37, 37), (47, 47)], 3.4)])

# Time: a face, its hands, and the zone marks at the quarters.
add("preferences-system-time", "clay",
    [shape(circle((32, 32), 17), 3.0),
     stroke([(32, 32), (32, 22)], 3.0),
     stroke([(32, 32), (40, 36)], 3.0),
     [shape(circle((32, 17), 1.7), 0), shape(circle((47, 32), 1.7), 0),
      shape(circle((17, 32), 1.7), 0)]])

# Printer: paper going in, a body, and paper coming out.
add("printer", "slate",
    [shape(rect(20, 14, 24, 11, 2.5), 3.0),
     shape(rect(13, 25, 38, 18, 4), 3.0),
     shape(rect(20, 39, 24, 11, 2.5), 3.0),
     shape(circle((45, 30), 1.9), 0)])

# Scanner: a document, and the bar that reads it.
add("scanner", "ink",
    [shape(rect(18, 14, 28, 30, 4), 3.0),
     stroke([(14, 46), (50, 46)], 3.4),
     stroke([(24, 23), (40, 23)], 2.6),
     stroke([(24, 31), (36, 31)], 2.6)])
