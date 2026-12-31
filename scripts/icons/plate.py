# SPDX-FileCopyrightText: 2026 Mori OS contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Mori's app-icon style: one plate, one grid, one contrast rule.

The theme already had a plate - the superellipse every application icon was
built on - but the icons on top of it were photographs. Each shipped SVG
carried a base64 PNG, so "scalable" meant scalable in name only: a dock at
96 px showed a 251 px bitmap blurred to fit, and there was no way to change
a colour, a weight or a corner without repainting the picture.

This module is the style those icons are drawn in, and it is what makes a row of
Mori's applications look like one set of objects rather than a shelf of pictures:

  * one plate, and it is one curve. The old plate was a rounded rectangle drawn
    as seven straight runs joined by eight arcs, and at dock size the eye read the
    joins: a straight edge, then a shoulder, then the corner. The plate here is a
    superellipse sampled and emitted as one continuous curve, so the turn tightens
    and loosens without ever arriving at a seam - the reason macOS tiles look
    machined rather than drawn, and the reason a 512 px tile of this still does.
  * one depth. A tile is lit from above: its own hue a little lifted at the top
    edge and a little deeper at the bottom, a rim of light along the top of the
    silhouette and a shade gathered along the bottom. All four paints come out of
    the plate's single hue, so a theme change or a new colour cannot produce a tile
    that is lit differently from the rest, and nothing here is a shadow that a
    re-colouring theme cannot reproduce.
  * one grid: a 64-unit canvas, one safe square a glyph has to live inside, one
    stroke weight, one corner radius.
  * one contrast rule. The glyph's colour is picked from the plate's own tones -
    and against the worse of the two, because the glyph does not get to sit only
    where the light is - so an icon added tomorrow cannot come out unreadable.
"""

from __future__ import annotations

import colorsys
import math
from dataclasses import dataclass, field

# The canvas every app icon is drawn on, and the plate that sits on it: inset 4 on
# every side, so 56 of the 64 units are tile and the rest is the margin the dock,
# the launcher and the bar all add to that.
CANVAS = 64.0
PLATE_INSET = 4.0

# The plate's corner. 2 is a circle and 10 is a square; 4.4 is the turn that reads
# as a machined object at every size, and the whole edge is this one curve, so the
# curvature goes on changing through the corner instead of stopping at a seam.
PLATE_EXPONENT = 4.4

# Corners are sampled, not approximated by hand. Eight points a quadrant is more
# than enough to carry the curve to a tenth of a unit, and it means the plate is
# derived from its definition rather than from somebody's nudged numbers.
PLATE_SAMPLES = 8


def squircle(inset: float = PLATE_INSET, exponent: float = PLATE_EXPONENT,
             samples: int = PLATE_SAMPLES) -> str:
    """The plate as one continuous curve: a superellipse, in cubic beziers.

    Each sample carries its own tangent, taken from the curve's derivative, and the
    handle is a third of the distance to the next sample - the usual construction,
    and the one that leaves neighbouring segments meeting with the same tangent
    instead of the same point.
    """
    centre = CANVAS / 2.0
    half = CANVAS / 2.0 - inset
    n = exponent

    def point(angle: float) -> tuple[float, float]:
        """A point on |x/a|^n + |y/b|^n = 1, by angle rather than by parameter."""
        cosine, sine = math.cos(angle), math.sin(angle)
        # The radius along that ray, solved from the definition.
        radius = (abs(cosine) ** n + abs(sine) ** n) ** (-1.0 / n)
        return centre + half * radius * cosine, centre + half * radius * sine

    def tangent(angle: float) -> tuple[float, float]:
        """The direction the curve runs at a point: its gradient turned a quarter turn.

        |x/a|^n + |y/b|^n = 1 has that gradient (n|x|^(n-2)x, n|y|^(n-2)y), so the
        tangent needs no finite differences and no guessing at handle directions.
        """
        cosine, sine = math.cos(angle), math.sin(angle)
        gx = n * abs(cosine) ** (n - 2) * cosine
        gy = n * abs(sine) ** (n - 2) * sine
        return -gy, gx

    parts = []
    quadrant = math.pi / 2.0
    for corner in range(4):
        start = corner * quadrant
        step = quadrant / samples
        for index in range(samples):
            a0, a1 = start + index * step, start + (index + 1) * step
            x0, y0 = point(a0)
            x1, y1 = point(a1)
            # Handle length: a third of the chord, which is what makes the curve pass
            # through both samples with matching tangents.
            chord = math.hypot(x1 - x0, y1 - y0)

            def handle(angle: float, backwards: bool) -> tuple[float, float]:
                tx, ty = tangent(angle)
                length = math.hypot(tx, ty) or 1.0
                scale = -chord / 3.0 / length if backwards else chord / 3.0 / length
                px, py = point(angle)
                return px + tx * scale, py + ty * scale

            c0x, c0y = handle(a0, False)
            c1x, c1y = handle(a1, True)
            if corner == 0 and index == 0:
                parts.append("M %.2f %.2f" % (x0, y0))
            parts.append("C %.2f %.2f %.2f %.2f %.2f %.2f" % (c0x, c0y, c1x, c1y, x1, y1))
    return " ".join(parts) + " Z"


PLATE = squircle()

# Everything a glyph draws lives inside this square, so a wide shape and a tall
# one read at the same weight in a row of the launcher.
SAFE = 14.0
EXTENT = 36.0

# The one stroke weight, and the one radius every corner of every glyph turns on.
STROKE = 3.0
RADIUS = 3.0

# The palette the tiles are cut from. macOS tiles are the reference for what makes
# a row of them read as a set: each is a saturated colour with real depth rather
# than a tint, none of them shares another's hue family, and they are dark enough
# that a glyph drawn in bone-white on top of any one of them is readable at the
# size a bar actually uses. Eight hues, held to that; two more - graphite and
# silver - for the machines and the panels, because a desktop whose settings page
# and terminal are both "blue-ish" is a desktop whose icons cannot be found by
# looking. `paper` and `cream` are what things are drawn in rather than plates,
# except where a document's own icon is deliberately the sheet it shows.
#
# The lightness of every one of them is a floor rather than a taste: a tile has to
# carry a bone-white glyph at 4.5:1 on its own colour and on its settled tone both,
# and check-icons.py says so, so a hue that gets lightened for a nicer screenshot
# fails the build instead of quietly becoming an icon nobody can read at 22 px.
PALETTE = {
    "pine": "#2A806A",
    "moss": "#537D2E",
    "amber": "#9F6416",
    "clay": "#B5522C",
    "plum": "#6C4491",
    "slate": "#46586A",
    "azure": "#2C63B8",
    "berry": "#A03450",
    "graphite": "#39434A",
    "silver": "#BFC7CE",
    "ink": "#22302C",
    "cream": "#EDE8DC",
    "paper": "#EAE3D3",
}

# The two colours a glyph is ever drawn in.
LIGHT = "#FCFBF8"
DARK = "#24332F"

# The plate's own depth, as a shift of its lightness. Everything a tile is made of
# comes out of these two numbers: the fill's two ends, and - because a rim and a
# shade are the same silhouette painted at the same place - the edge.
LIFT = 0.055
SETTLE = -0.075

# Where the depth happens, as a fraction of the tile from each edge: exactly the
# margin between the plate's edge and the safe square. That is not a stylistic
# preference, it is the reason the contrast rule below can be stated without an
# asterisk - a glyph stands on its plate's own colour from the first unit of the
# safe square to the last, and the lifted and settled tones are only ever behind
# the tile's margin, where no glyph reaches.
TONE_SPAN = (SAFE - PLATE_INSET) / (CANVAS - 2 * PLATE_INSET)

# The rim of light along the top of the plate and the shade gathered along its
# bottom, as alphas. A tile is lit from above; these are the only two places where
# that is said, and both are the plate's own silhouette rather than a shadow laid
# behind it, so nothing about the icon's bounding box or its hit area moves.
RIM = 0.16
SHADE = 0.13


def rgb(colour: str) -> tuple[float, float, float]:
    value = int(colour[1:], 16)
    return ((value >> 16) & 0xFF) / 255.0, ((value >> 8) & 0xFF) / 255.0, (value & 0xFF) / 255.0


def hexed(red: float, green: float, blue: float) -> str:
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(c * 255))) for c in (red, green, blue))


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


def shift(colour: str, amount: float) -> str:
    """The same colour with its lightness moved, and nothing else moved.

    Only lightness, so a plate's two tones are unmistakably the plate - which is
    what lets check-icons.py allow these gradients and refuse every other one.
    """
    hue, lightness, saturation = colorsys.rgb_to_hls(*rgb(colour))
    return hexed(*colorsys.hls_to_rgb(hue, max(0.0, min(1.0, lightness + amount)), saturation))


def tones(plate_colour: str) -> tuple[str, str]:
    """A plate's two tones: its hue lifted at the top edge and settled at the bottom."""
    return shift(plate_colour, LIFT), shift(plate_colour, SETTLE)


def glyph_colour(plate_colour: str) -> str:
    """The colour a glyph takes on a plate: the one that reads across the whole tile.

    Not a per-icon decision. Measured against the plate's own colour and against its
    settled bottom tone, which is the worse of the two places a glyph can stand -
    the lifted tone is behind the margin, where no glyph goes. check-icons.py then
    insists the pair clears 4.5:1 at both.
    """
    _, settled = tones(plate_colour)

    def worst(colour: str) -> float:
        return min(contrast(plate_colour, colour), contrast(settled, colour))

    return DARK if worst(DARK) > worst(LIGHT) else LIGHT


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

    def point(angle: float) -> tuple[float, float]:
        rad = math.radians(angle)
        return centre[0] + radius * math.cos(rad), centre[1] + radius * math.sin(rad)

    x0, y0 = point(start)
    x1, y1 = point(end)
    large = 1 if (end - start) % 360 > 180 else 0
    return "M %.2f %.2f A %.2f %.2f 0 %d 1 %.2f %.2f" % (x0, y0, radius, radius, large, x1, y1)


def gear(centre: tuple[float, float], outer: float, teeth: int = 8) -> str:
    """A cog: a ring whose edge pushes out at each tooth, rounded at every turn."""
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


def identifier(icon: Icon) -> str:
    """The id the plate's paints are named after: the icon's own, usable in a url()."""
    return "mori-%s" % icon.name.replace(".", "_").replace(" ", "_")


def plate_body(icon: Icon) -> tuple[list[str], list[str]]:
    """The tile itself: its two tones, its rim, its shade, its edge.

    Four paints, all of them the plate's own silhouette, and three of them graded
    between colours that are the plate's hue with its lightness moved. That is the
    only reason check-icons.py accepts a gradient at all: every stop can be
    recomputed from the icon's one colour, so a theme that re-colours tiles
    re-colours their depth with them, and a gradient somebody hand-picked cannot
    get in.
    """
    ground = PALETTE[icon.plate]
    top, settled = tones(ground)
    key = identifier(icon)
    stops = 'x1="0" y1="%.2f" x2="0" y2="%.2f" gradientUnits="userSpaceOnUse"' % (
        PLATE_INSET, CANVAS - PLATE_INSET)
    defs = [
        # Lifted at the top edge and settled at the bottom, with the plate's own
        # colour across everything the glyph can stand on.
        '<linearGradient id="%s-fill" %s>'
        '<stop offset="0" stop-color="%s"/>'
        '<stop offset="%.3f" stop-color="%s"/>'
        '<stop offset="%.3f" stop-color="%s"/>'
        '<stop offset="1" stop-color="%s"/>'
        '</linearGradient>' % (key, stops, top, TONE_SPAN, ground, 1.0 - TONE_SPAN, ground, settled),
        '<linearGradient id="%s-rim" %s>'
        '<stop offset="0" stop-color="%s" stop-opacity="%.2f"/>'
        '<stop offset="0.45" stop-color="%s" stop-opacity="0"/>'
        '</linearGradient>' % (key, stops, LIGHT, RIM, LIGHT),
        '<linearGradient id="%s-shade" %s>'
        '<stop offset="0.55" stop-color="#000000" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000000" stop-opacity="%.2f"/>'
        '</linearGradient>' % (key, stops, SHADE),
    ]
    return defs, [
        '<path d="%s" fill="url(#%s-fill)"/>' % (PLATE, key),
        '<path d="%s" fill="none" stroke="url(#%s-rim)" stroke-width="1.6"/>' % (PLATE, key),
        '<path d="%s" fill="none" stroke="url(#%s-shade)" stroke-width="1.6"/>' % (PLATE, key),
        # The plate's own edge: a hairline of black the rest of the theme puts round
        # a tile, so the set reads as raised rather than as flat colour on the desk.
        '<path d="%s" fill="none" stroke="#000000" stroke-opacity="0.05" stroke-width="1"/>' % PLATE,
    ]


def svg(icon: Icon) -> str:
    """One icon as SVG: the plate if it has one, and the glyph on top."""
    ground = PALETTE[icon.plate] if icon.plate else ""
    ink = glyph_colour(ground) if ground else DARK
    body = []
    defs: list[str] = []
    if ground:
        defs, body = plate_body(icon)
    for part in icon.parts:
        colour = part.colour or ink
        if part.fill:
            body.append('<path d="%s" fill="%s"/>' % (part.d, colour))
        else:
            body.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" '
                        'stroke-linecap="round" stroke-linejoin="round"/>' % (part.d, colour, part.width))
    head = "\n <defs>\n  %s\n </defs>" % "\n  ".join(defs) if defs else ""
    return ('<svg width="64" height="64" viewBox="0 0 64 64" fill="none" '
            'xmlns="http://www.w3.org/2000/svg">\n%s\n%s\n</svg>\n'
            % (head, "\n".join(body)))


def colours(icon: Icon) -> list[str]:
    """Every colour an icon actually puts on screen, plate included."""
    out = [PALETTE[icon.plate]] if icon.plate else []
    if icon.plate:
        out.extend(tones(PALETTE[icon.plate]))
    ink = glyph_colour(PALETTE[icon.plate]) if icon.plate else DARK
    out.extend(part.colour or ink for part in icon.parts)
    return out
