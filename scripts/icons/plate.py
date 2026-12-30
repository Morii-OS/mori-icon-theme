# SPDX-FileCopyrightText: 2026 Mori OS contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Mori's app-icon style: one plate, one grid, one contrast rule.

The theme already had a plate - the superellipse every application icon was
built on - but the icons on top of it were photographs. Each shipped SVG
carried a base64 PNG, so "scalable" meant scalable in name only: a dock at
96 px showed a 251 px bitmap blurred to fit, and there was no way to change
a colour, a weight or a corner without repainting the picture.

This module is the style those icons are now drawn in. The plate is the same
geometry the rest of the theme uses, so nothing about the silhouette changes.
What is fixed here is everything else: one 64-unit canvas, one safe area a
glyph has to live inside, one stroke weight, one corner radius, and a rule
that picks the glyph's colour from the plate's own luminance rather than by
hand, so an icon added tomorrow cannot come out unreadable.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# The canvas every app icon is drawn on, and the plate that sits on it. The path
# is the theme's own superellipse, taken from src/apps/scalable/cutefish-application-plate.svg
# so a generated icon and a hand-made one share an edge exactly.
CANVAS = 64.0
PLATE = ("M 23.88 4 H 40.12 C 41.435 4 42.75 4 44.065 4.052 C 45.38 4.104 46.694 4.207 48.009 4.423 "
         "C 49.324 4.639 50.639 4.964 51.954 5.51 C 53.269 6.055 54.584 6.786 55.899 8.101 "
         "C 57.214 9.416 57.945 10.731 58.49 12.046 C 59.036 13.361 59.361 14.676 59.577 15.991 "
         "C 59.793 17.306 59.896 18.62 59.948 19.935 C 60 21.25 60 22.565 60 23.88 V 40.12 "
         "C 60 41.435 60 42.75 59.948 44.065 C 59.896 45.38 59.793 46.694 59.577 48.009 "
         "C 59.324 49.324 59.036 50.639 58.49 51.954 C 57.945 53.269 57.214 54.584 55.899 55.899 "
         "C 54.584 57.214 53.269 57.945 51.954 58.49 C 50.639 59.036 49.324 59.361 48.009 59.577 "
         "C 46.694 59.793 45.38 59.896 44.065 59.948 C 42.75 60 41.435 60 40.12 60 H 23.88 "
         "C 22.565 60 21.25 60 19.935 59.948 C 18.62 59.896 17.306 59.793 15.991 59.577 "
         "C 14.676 59.361 13.361 59.036 12.046 58.49 C 10.731 57.945 9.416 57.214 8.101 55.899 "
         "C 6.786 54.584 6.055 53.269 5.51 51.954 C 4.964 50.639 4.639 49.324 4.423 48.009 "
         "C 4.207 46.694 4.104 45.38 4.052 44.065 C 4 42.75 4 41.435 4 40.12 V 23.88 "
         "C 4 22.565 4 21.25 4.052 19.935 C 4.104 18.62 4.207 17.306 4.423 15.991 "
         "C 4.639 14.676 4.964 13.361 5.51 12.046 C 6.055 10.731 6.786 9.416 8.101 8.101 "
         "C 9.416 6.786 10.731 6.055 12.046 5.51 C 13.361 4.964 14.676 4.639 15.991 4.423 "
         "C 17.306 4.207 18.62 4.104 19.935 4.052 C 21.25 4 22.565 4 23.88 4 Z")

# Everything a glyph draws lives inside this square, so a wide shape and a tall
# one read at the same weight in a row of the launcher.
SAFE = 14.0
EXTENT = 36.0

# The one stroke weight, and the one radius every corner of every glyph turns on.
STROKE = 3.0
RADIUS = 3.0

# The palette is the desktop's own: the pine the theme highlights with, the ink
# it writes text in, the cream it lays behind that, and eight hues held at the
# same chroma and lightness so a row of tiles reads as one set rather than as a
# shelf of unrelated pictures. Two of them - cream and paper - are the colours
# things are drawn in rather than plates to be drawn on, which is why no app
# tile below uses them.
PALETTE = {
    "pine": "#4FB39D",
    "moss": "#6E9E58",
    "amber": "#D9A441",
    "clay": "#C8734F",
    "plum": "#8E6BA0",
    "slate": "#4A5A66",
    "azure": "#3F79A8",
    "berry": "#A9526F",
    "ink": "#24332F",
    "cream": "#EDE8DC",
    "paper": "#F7F4EC",
}

# The two colours a glyph is ever drawn in.
LIGHT = "#FCFBF8"
DARK = "#24332F"


def rgb(colour: str) -> tuple[float, float, float]:
    value = int(colour[1:], 16)
    return ((value >> 16) & 0xFF) / 255.0, ((value >> 8) & 0xFF) / 255.0, (value & 0xFF) / 255.0


def luminance(colour: str) -> float:
    """WCAG's relative luminance, which is what the contrast rule below uses."""
    def channel(value: float) -> float:
        return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4
    red, green, blue = rgb(colour)
    return 0.2126 * channel(red) + 0.7152 * channel(green) + 0.0722 * channel(blue)


def contrast(first: str, second: str) -> float:
    a, b = luminance(first), luminance(second)
    high, low = max(a, b), min(a, b)
    return (high + 0.05) / (low + 0.05)


def glyph_colour(plate: str) -> str:
    """The colour a glyph takes on a plate: whichever of the two reads better.

    Not a per-icon decision. A palette that grows a ninth colour cannot produce
    an unreadable icon, because this picks the ink from the plate's own
    luminance and check-icons.py then insists the pair clears 4.5:1.
    """
    return DARK if contrast(plate, LIGHT) < contrast(plate, DARK) else LIGHT


@dataclass
class Part:
    """One path of a glyph.

    colour="" means "the ink this plate takes", which is what an app glyph wants.
    A name says otherwise, which is what a folder or a sheet of paper wants: the
    object is its own colours, not a mark on a tile.
    """

    d: str
    fill: bool = False
    width: float = STROKE
    colour: str = ""


@dataclass
class Icon:
    """One icon: its name, the plate it sits on ("" for none), and its parts."""

    name: str
    plate: str
    parts: list[Part] = field(default_factory=list)


def rect(x: float, y: float, w: float, h: float, r: float = RADIUS) -> str:
    """A rounded rectangle as a path, the way every corner in the set turns."""
    r = min(r, w / 2.0, h / 2.0)
    return ("M %.2f %.2f H %.2f A %.2f %.2f 0 0 1 %.2f %.2f V %.2f A %.2f %.2f 0 0 1 %.2f %.2f "
            "H %.2f A %.2f %.2f 0 0 1 %.2f %.2f V %.2f A %.2f %.2f 0 0 1 %.2f %.2f Z"
            % (x + r, y, x + w - r, r, r, x + w, y + r, y + h - r, r, r, x + w - r, y + h,
               x + r, r, r, x, y + h - r, y + r, r, r, x + r, y))


def line(points: list[tuple[float, float]]) -> str:
    out = "M %.2f %.2f" % points[0]
    out += "".join(" L %.2f %.2f" % p for p in points[1:])
    return out


def circle(centre: tuple[float, float], radius: float) -> str:
    x, y = centre
    return ("M %.2f %.2f A %.2f %.2f 0 1 1 %.2f %.2f A %.2f %.2f 0 1 1 %.2f %.2f Z"
            % (x - radius, y, radius, radius, x + radius, y, radius, radius, x - radius, y))


def stroke(points: list[tuple[float, float]], width: float = STROKE, colour: str = "") -> Part:
    return Part(line(points), False, width, colour)


def shape(d: str, width: float = 0.0, colour: str = "") -> Part:
    """A closed path: filled when it has no width, ringed when it does.

    colour="" takes the ink of its plate; a name is how a glyph gets a second
    colour, which is only ever needed to separate two marks that touch.
    """
    return Part(d, width == 0.0, width, colour)


def arc(centre: tuple[float, float], radius: float, start: float, end: float) -> str:
    """Part of a circle, in degrees, sweeping clockwise from the +x axis."""
    import math

    def point(angle: float) -> tuple[float, float]:
        rad = math.radians(angle)
        return centre[0] + radius * math.cos(rad), centre[1] + radius * math.sin(rad)

    x0, y0 = point(start)
    x1, y1 = point(end)
    large = 1 if (end - start) % 360 > 180 else 0
    return "M %.2f %.2f A %.2f %.2f 0 %d 1 %.2f %.2f" % (x0, y0, radius, radius, large, x1, y1)


def gear(centre: tuple[float, float], outer: float, teeth: int = 8) -> str:
    """A cog: a ring whose edge pushes out at each tooth, rounded at every turn."""
    import math

    inner = outer * 0.76
    step = 360.0 / teeth
    out = []
    for index in range(teeth):
        base = index * step
        for angle, radius in ((base - step * 0.22, inner), (base - step * 0.10, outer),
                              (base + step * 0.10, outer), (base + step * 0.22, inner)):
            rad = math.radians(angle)
            out.append((centre[0] + radius * math.cos(rad), centre[1] + radius * math.sin(rad)))
    d = "M %.2f %.2f" % out[0] + "".join(" L %.2f %.2f" % p for p in out[1:]) + " Z"
    return d


def poly(points: list[tuple[float, float]], close: bool = True) -> str:
    d = line(points)
    return (d + " Z") if close else d


def flatten(parts) -> list[Part]:
    """A glyph's parts, however they were grouped in the source."""
    out = []
    for part in parts:
        if isinstance(part, (list, tuple)):
            out.extend(flatten(part))
        else:
            out.append(part)
    return out


def svg(icon: Icon) -> str:
    """One icon as SVG: the plate if it has one, and the glyph on top."""
    ground = PALETTE[icon.plate] if icon.plate else ""
    ink = glyph_colour(ground) if ground else DARK
    body = []
    if ground:
        body.append('<path d="%s" fill="%s"/>' % (PLATE, ground))
        # The plate's own edge: a hairline of its darker self, the same 5% black the
        # rest of the theme puts round a tile, so the set reads as raised rather
        # than as flat colour on the desktop.
        body.append('<path d="%s" fill="none" stroke="#000000" stroke-opacity="0.06" stroke-width="1"/>' % PLATE)
    for part in icon.parts:
        colour = part.colour or ink
        if part.fill:
            body.append('<path d="%s" fill="%s"/>' % (part.d, colour))
        else:
            body.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" '
                        'stroke-linecap="round" stroke-linejoin="round"/>' % (part.d, colour, part.width))
    return ('<svg width="64" height="64" viewBox="0 0 64 64" fill="none" '
            'xmlns="http://www.w3.org/2000/svg">\n%s\n</svg>\n' % "\n".join(body))


def colours(icon: Icon) -> list[str]:
    """Every colour an icon actually puts on screen, plate included."""
    out = [PALETTE[icon.plate]] if icon.plate else []
    ink = glyph_colour(PALETTE[icon.plate]) if icon.plate else DARK
    out.extend(part.colour or ink for part in icon.parts)
    return out
