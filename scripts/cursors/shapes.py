# SPDX-FileCopyrightText: 2026 Mori OS contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Mori's pointer shapes, as geometry rather than as pictures.

Every shape is drawn on a grid 32 units wide, of which the central 24 is what
a cursor of the nominal size occupies: the compositor asks for 24, 32, 48 or 64
and the whole drawing scales with the number. Nothing here is a bitmap, so a
size the desktop has never used is no harder than one it has.

A shape is two lists of parts. `outline` is filled and stroked in the outline
colour, with the stroke twice as wide as the line that ends up showing, which
expands the silhouette by exactly that much - so where two parts of a shape
overlap, as the finger of a hand overlaps its palm, the outline runs around the
pair and not between them. `detail` is drawn afterwards in the outline colour
and carries what a shape says with a mark rather than a silhouette: the plus of
an alias, the slash of a refused drop, the lines of a hand's knuckles.

Colours come from the tone, so light and dark are the same drawing. They are the
desktop's own ink and ground, the values Settings and the theme use, and not a
second palette kept up to date by hand.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from math import cos, radians, sin

GRID = 32.0
# The nominal cursor occupies the middle 24 units; a shape reaching past it does
# so because a pointer is taller than it is wide.
MARGIN = (GRID - 24.0) / 2.0
# How far the outline stands out from the silhouette, in grid units.
OUTLINE = 1.35


def pt(x: float, y: float) -> str:
    return "%.2f %.2f" % (x, y)


def path(points: list[tuple[float, float]], close: bool = True) -> str:
    if not points:
        return ""
    out = "M " + pt(*points[0])
    out += "".join(" L " + pt(*p) for p in points[1:])
    return out + (" Z" if close else "")


def line(points: list[tuple[float, float]]) -> str:
    return path(points, close=False)


def arc(centre: tuple[float, float], radius: float, fromAngle: float, toAngle: float) -> str:
    """An open arc, angles in degrees, clockwise from the positive x axis."""
    steps = max(2, int(abs(toAngle - fromAngle) / 12.0))
    points = []
    for index in range(steps + 1):
        angle = radians(fromAngle + (toAngle - fromAngle) * index / steps)
        points.append((centre[0] + radius * cos(angle), centre[1] + radius * sin(angle)))
    return line(points)


@dataclass
class Part:
    """A piece of a shape: a path, with the marks that draw it."""

    d: str
    fill: bool = True
    width: float = 0.0
    cap: str = "round"


def polygon(points, **kwargs) -> Part:
    return Part(path(points), True, 0.0, **kwargs)


def stroke(points, width: float, **kwargs) -> Part:
    """A line of a given width: filled as nothing, drawn as a stroke."""
    return Part(line(points), False, width, **kwargs)


def circle(centre, radius: float, **kwargs) -> Part:
    x, y = centre
    # Two arcs make a closed circle, which path commands can do exactly.
    d = ("M %s A %.2f %.2f 0 1 0 %s A %.2f %.2f 0 1 0 %s Z"
         % (pt(x - radius, y), radius, radius, pt(x + radius, y), radius, radius, pt(x - radius, y)))
    return Part(d, True, 0.0, **kwargs)


def ring(centre, radius: float, width: float) -> Part:
    return Part(circle(centre, radius).d, False, width)


def rounded(rect: tuple[float, float, float, float], radius: float, **kwargs) -> Part:
    x, y, w, h = rect
    r = min(radius, w / 2.0, h / 2.0)
    d = ("M %s L %s A %.2f %.2f 0 0 1 %s L %s A %.2f %.2f 0 0 1 %s L %s A %.2f %.2f 0 0 1 %s "
         "L %s A %.2f %.2f 0 0 1 %s Z"
         % (pt(x + r, y), pt(x + w - r, y), r, r, pt(x + w, y + r), pt(x + w, y + h - r), r, r,
            pt(x + w - r, y + h), pt(x + r, y + h), r, r, pt(x, y + h - r), pt(x, y + r), r, r,
            pt(x + r, y)))
    return Part(d, True, 0.0, **kwargs)


@dataclass
class Shape:
    """One pointer: what is outlined, what is drawn on top, and where it points."""

    outline: list[Part] = field(default_factory=list)
    detail: list[Part] = field(default_factory=list)
    hot: tuple[float, float] = (MARGIN, MARGIN)
    # Frames of an animation, in place of a single drawing.
    frames: list[tuple[list[Part], list[Part]]] | None = None
    delay: int = 90


# ---------------------------------------------------------------- primitives

# The pointer: a flat-tipped arrow whose tail runs down to the right. The hot
# spot is the tip, the one pixel of the whole desktop that is under the mouse.
ARROW_TIP = (MARGIN + 1.0, MARGIN + 0.5)
ARROW = [
    ARROW_TIP,
    (MARGIN + 1.0, MARGIN + 16.5),
    (MARGIN + 5.1, MARGIN + 12.7),
    (MARGIN + 8.0, MARGIN + 19.4),
    (MARGIN + 11.3, MARGIN + 18.1),
    (MARGIN + 8.4, MARGIN + 11.6),
    (MARGIN + 14.2, MARGIN + 11.3),
]


def arrow(scale: float = 1.0, at: tuple[float, float] = ARROW_TIP) -> list[Part]:
    """The pointer, shrunk about its tip, as the badge cursors carry a smaller one."""
    points = [(at[0] + (x - at[0]) * scale, at[1] + (y - at[1]) * scale) for x, y in ARROW]
    return [polygon(points)]


# A two-headed arrow along one direction, centred on the canvas: the resize
# family is this shape, turned.
def double_arrow(away: tuple[float, float], length: float = 9.5, head: float = 4.2) -> list[Part]:
    cx, cy = GRID / 2.0, GRID / 2.0
    ux, uy = away
    vx, vy = -uy, ux  # across the shaft
    far = (cx + ux * length, cy + uy * length)
    near = (cx - ux * length, cy - uy * length)
    tip = (far[0] + ux * head, far[1] + uy * head)
    bar = (far[0] - ux * head * 0.15, far[1] - uy * head * 0.15)
    left = (bar[0] + vx * head, bar[1] + vy * head)
    right = (bar[0] - vx * head, bar[1] - vy * head)
    back = (near[0] - ux * head, near[1] - uy * head)
    nbar = (near[0] + ux * head * 0.15, near[1] + uy * head * 0.15)
    nleft = (nbar[0] + vx * head, nbar[1] + vy * head)
    nright = (nbar[0] - vx * head, nbar[1] - vy * head)
    shaft = stroke([near, far], 3.1)
    return [shaft, polygon([tip, left, right]), polygon([back, nleft, nright])]


def single_arrow(towards: tuple[float, float], length: float = 9.0, head: float = 4.4) -> list[Part]:
    cx, cy = GRID / 2.0, GRID / 2.0
    ux, uy = towards
    vx, vy = -uy, ux
    end = (cx + ux * length, cy + uy * length)
    start = (cx - ux * length * 0.55, cy - uy * length * 0.55)
    tip = (cx + ux * (length + head), cy + uy * (length + head))
    bar = (end[0], end[1])
    return [stroke([start, end], 3.1),
            polygon([tip, (bar[0] + vx * head, bar[1] + vy * head), (bar[0] - vx * head, bar[1] - vy * head)])]


def cross_parts(arms: float, head: float) -> list[Part]:
    """Four arrowheads from the middle: the move and all-scroll shape."""
    parts: list[Part] = []
    for direction in [(0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)]:
        parts += single_arrow(direction, arms, head)
    return parts


# A hand is drawn on the same grid as the arrow. Four finger columns stand on the
# palm; a raised one reaches up, a folded one only shows its knuckle.
HAND_STEP = 3.5
HAND_WIDTH = 2.9
HAND_FIRST = GRID / 2.0 - 1.5 * HAND_STEP
HAND_RAISED = GRID / 2.0 - 12.6
HAND_FOLDED = GRID / 2.0 - 7.2
HAND_PALM = GRID / 2.0 - 2.0


def hand(fingers: int, curled: bool) -> tuple[list[Part], list[Part]]:
    """A pointing hand: `fingers` raised, the rest folded into the palm.

    Returns the silhouette and the marks drawn over it. Fingers of a hand are
    barely a pixel apart at cursor sizes, so the outline alone would merge them
    into one mass; the seams between them are what makes it read as a hand.
    """
    cx, cy = GRID / 2.0, GRID / 2.0
    outline = [rounded((cx - 5.4, HAND_PALM, 10.8, 11.6), 4.4),
               rounded((cx - 8.8, cy + 0.4, 4.4, 7.6), 2.2)]
    detail: list[Part] = []
    tops = []
    for index in range(4):
        x = HAND_FIRST + index * HAND_STEP
        top = HAND_RAISED if index < fingers else HAND_FOLDED
        tops.append(top)
        outline.append(rounded((x - HAND_WIDTH / 2, top, HAND_WIDTH, HAND_PALM + 2.6 - top), HAND_WIDTH / 2))
    for index in range(3):
        x = HAND_FIRST + (index + 0.5) * HAND_STEP
        top = max(tops[index], tops[index + 1])
        detail.append(stroke([(x, top + 2.4), (x, HAND_PALM + 1.4)], 1.25))
    if curled:
        # The back of a closed hand, a band across the knuckles.
        outline.append(rounded((cx - 5.0, HAND_FOLDED + 1.4, 10.0, 5.4), 2.6))
    return outline, detail


def magnifier(centre: tuple[float, float], radius: float) -> list[Part]:
    x, y = centre
    return [circle(centre, radius),
            stroke([(x + radius * 0.72, y + radius * 0.72), (x + radius + 4.4, y + radius + 4.4)], 3.4)]


def badge_centre(scale: float = 1.0) -> tuple[float, float]:
    """Where a mark sits beside the pointer: low right, clear of its tip."""
    return (MARGIN + 14.6, MARGIN + 15.2)


def plus(at: tuple[float, float], size: float = 4.6, width: float = 2.4) -> list[Part]:
    x, y = at
    return [stroke([(x - size, y), (x + size, y)], width), stroke([(x, y - size), (x, y + size)], width)]


def square(at: tuple[float, float], size: float = 4.4, width: float = 2.2) -> list[Part]:
    """A closed block, as the copy cursor carries a page: filled, so the outline
    pass leaves its inside the ground colour rather than solid ink."""
    x, y = at
    return [rounded((x - size, y - size, 2 * size, 2 * size), 1.5)]


def refused(at: tuple[float, float], radius: float = 5.4, width: float = 2.3) -> list[Part]:
    x, y = at
    return [stroke([(x - radius, y - radius), (x + radius, y + radius)], width)]


# -------------------------------------------------------------------- shapes

SHAPES: dict[str, Shape] = {}


def add(name: str, shape: Shape) -> None:
    SHAPES[name] = shape


add("default", Shape(outline=arrow(), hot=ARROW_TIP))
# X11's other arrow, the same silhouette turned about the vertical centre line.
# An X client asking for right_ptr wants an arrow facing right, not a different
# pointer, so this is one drawing mirrored and its tip moved with it.
add("right_ptr", Shape(outline=[polygon([(GRID - x, y) for x, y in ARROW])],
                       hot=(GRID - ARROW_TIP[0], ARROW_TIP[1])))
# A menu is a small block, not another arrow: the pointer over something that has
# a right-click menu of its own.
add("context-menu", Shape(outline=arrow() + [rounded((MARGIN + 10.8, MARGIN + 11.4, 9.4, 7.6), 2.4)],
                          detail=[stroke([(MARGIN + 12.6, MARGIN + 14.0), (MARGIN + 18.4, MARGIN + 14.0)], 1.4),
                                  stroke([(MARGIN + 12.6, MARGIN + 16.4), (MARGIN + 18.4, MARGIN + 16.4)], 1.4)],
                          hot=ARROW_TIP))
add("help", Shape(outline=arrow() + [circle((MARGIN + 15.4, MARGIN + 15.0), 5.4)],
                  detail=[Part("M %.2f %.2f A 2.6 2.6 0 1 1 %.2f %.2f" %
                               (MARGIN + 14.1, MARGIN + 13.4, MARGIN + 15.6, MARGIN + 16.4), False, 2.1),
                          circle((MARGIN + 15.5, MARGIN + 18.6), 1.15)],
                  hot=ARROW_TIP))
add("pointer", Shape(outline=hand(1, False)[0], detail=hand(1, False)[1],
                   hot=(HAND_FIRST, HAND_RAISED + 0.6)))
add("alias", Shape(outline=arrow() + plus(badge_centre()),
                   detail=[], hot=ARROW_TIP))
add("copy", Shape(outline=arrow() + square((MARGIN + 15.6, MARGIN + 15.4)), hot=ARROW_TIP))
add("move", Shape(outline=cross_parts(7.4, 4.2), hot=(GRID / 2.0, GRID / 2.0)))
add("all-scroll", Shape(outline=cross_parts(7.4, 4.2) + [circle((GRID / 2.0, GRID / 2.0), 2.6)],
                        hot=(GRID / 2.0, GRID / 2.0)))
add("no-drop", Shape(outline=arrow() + [circle(badge_centre(), 5.4)], detail=refused(badge_centre()),
                     hot=ARROW_TIP))
add("not-allowed", Shape(outline=[circle((GRID / 2.0, GRID / 2.0), 9.2)],
                         detail=[stroke([(GRID / 2.0 - 6.4, GRID / 2.0 + 6.4), (GRID / 2.0 + 6.4, GRID / 2.0 - 6.4)],
                                        2.8)],
                         hot=(GRID / 2.0, GRID / 2.0)))
add("grab", Shape(outline=hand(4, False)[0], detail=hand(4, False)[1],
                hot=(GRID / 2.0, GRID / 2.0 - 5.0)))
add("grabbing", Shape(outline=hand(0, True)[0], detail=hand(0, True)[1],
                    hot=(GRID / 2.0, GRID / 2.0 - 2.0)))
add("text", Shape(outline=[stroke([(GRID / 2.0, MARGIN + 3.5), (GRID / 2.0, GRID - MARGIN - 3.5)], 2.4),
                           stroke([(GRID / 2.0 - 4.6, MARGIN + 3.5), (GRID / 2.0 + 4.6, MARGIN + 3.5)], 2.4),
                           stroke([(GRID / 2.0 - 4.6, GRID - MARGIN - 3.5), (GRID / 2.0 + 4.6, GRID - MARGIN - 3.5)],
                                  2.4)],
                  hot=(GRID / 2.0, GRID / 2.0)))
add("vertical-text", Shape(outline=[stroke([(MARGIN + 3.5, GRID / 2.0), (GRID - MARGIN - 3.5, GRID / 2.0)], 2.4),
                                    stroke([(MARGIN + 3.5, GRID / 2.0 - 4.6), (MARGIN + 3.5, GRID / 2.0 + 4.6)], 2.4),
                                    stroke([(GRID - MARGIN - 3.5, GRID / 2.0 - 4.6),
                                            (GRID - MARGIN - 3.5, GRID / 2.0 + 4.6)], 2.4)],
                           hot=(GRID / 2.0, GRID / 2.0)))
add("crosshair", Shape(outline=[stroke([(GRID / 2.0, MARGIN + 1.5), (GRID / 2.0, GRID - MARGIN - 1.5)], 2.2),
                                stroke([(MARGIN + 1.5, GRID / 2.0), (GRID - MARGIN - 1.5, GRID / 2.0)], 2.2),
                                circle((GRID / 2.0, GRID / 2.0), 1.05)],
                       hot=(GRID / 2.0, GRID / 2.0)))
add("cell", Shape(outline=[stroke([(GRID / 2.0, MARGIN + 2.0), (GRID / 2.0, GRID - MARGIN - 2.0)], 5.4),
                           stroke([(MARGIN + 2.0, GRID / 2.0), (GRID - MARGIN - 2.0, GRID / 2.0)], 5.4)],
                  hot=(GRID / 2.0, GRID / 2.0)))
add("zoom-in", Shape(outline=magnifier((MARGIN + 8.0, MARGIN + 8.0), 6.2),
                     detail=plus((MARGIN + 8.0, MARGIN + 8.0), 3.2, 2.2), hot=(MARGIN + 8.0, MARGIN + 8.0)))
add("zoom-out", Shape(outline=magnifier((MARGIN + 8.0, MARGIN + 8.0), 6.2),
                      detail=[stroke([(MARGIN + 4.8, MARGIN + 8.0), (MARGIN + 11.2, MARGIN + 8.0)], 2.2)],
                      hot=(MARGIN + 8.0, MARGIN + 8.0)))

# The resize family, one shape turned.
for name, direction in [("e-resize", (1.0, 0.0)), ("w-resize", (-1.0, 0.0)),
                        ("n-resize", (0.0, -1.0)), ("s-resize", (0.0, 1.0))]:
    add(name, Shape(outline=single_arrow(direction), hot=(GRID / 2.0, GRID / 2.0)))

SQRT2 = 0.7071
for name, direction in [("ne-resize", (SQRT2, -SQRT2)), ("nw-resize", (-SQRT2, -SQRT2)),
                        ("se-resize", (SQRT2, SQRT2)), ("sw-resize", (-SQRT2, SQRT2))]:
    add(name, Shape(outline=single_arrow(direction, 7.6, 4.2), hot=(GRID / 2.0, GRID / 2.0)))

for name, direction in [("ew-resize", (1.0, 0.0)), ("ns-resize", (0.0, 1.0)),
                        ("nesw-resize", (SQRT2, -SQRT2)), ("nwse-resize", (SQRT2, SQRT2))]:
    add(name, Shape(outline=double_arrow(direction), hot=(GRID / 2.0, GRID / 2.0)))

# Columns of text, moved apart: the double arrow between two bars.
add("col-resize", Shape(outline=double_arrow((1.0, 0.0), 6.4, 3.8)
                        + [stroke([(MARGIN + 3.6, MARGIN + 5.0), (MARGIN + 3.6, GRID - MARGIN - 5.0)], 2.4),
                           stroke([(GRID - MARGIN - 3.6, MARGIN + 5.0), (GRID - MARGIN - 3.6, GRID - MARGIN - 5.0)],
                                  2.4)],
                      hot=(GRID / 2.0, GRID / 2.0)))
add("row-resize", Shape(outline=double_arrow((0.0, 1.0), 6.4, 3.8)
                        + [stroke([(MARGIN + 5.0, MARGIN + 3.6), (GRID - MARGIN - 5.0, MARGIN + 3.6)], 2.4),
                           stroke([(MARGIN + 5.0, GRID - MARGIN - 3.6), (GRID - MARGIN - 3.6, GRID - MARGIN - 3.6)],
                                  2.4)],
                      hot=(GRID / 2.0, GRID / 2.0)))


# ---------------------------------------------------------------- animations

def spinner(centre: tuple[float, float], radius: float, width: float, turned: float) -> Part:
    """An arc with a gap, the gap where the ring is not: turned frame by frame."""
    return Part(arc(centre, radius, turned, turned + 292.0), False, width)


# The busy ring on its own, and the pointer carrying the same ring: one drawing
# turned about its centre, so both animations are six frames rather than a film.
add("wait", Shape(frames=[([], [spinner((GRID / 2.0, GRID / 2.0), 8.2, 3.0, angle)])
                           for angle in range(0, 360, 60)],
                  hot=(GRID / 2.0, GRID / 2.0), delay=90))
add("progress", Shape(frames=[(arrow(), [spinner(badge_centre(), 5.6, 2.6, angle)])
                              for angle in range(0, 360, 60)],
                      hot=ARROW_TIP, delay=90))

# ------------------------------------------------------------------- aliases
# The names X11 has always used, and the ones the toolkit's own callers pass.
ALIASES = {
    "left_ptr": "default",
    "arrow": "default",
    "top_left_arrow": "default",
    "based_arrow_down": "default",
    "hand2": "pointer",
    "hand1": "pointer",
    "closedhand": "grabbing",
    "openhand": "grab",
    "fleur": "move",
    "size_all": "move",
    "xterm": "text",
    "ibeam": "text",
    "watch": "wait",
    "left_ptr_watch": "progress",
    "sb_h_double_arrow": "ew-resize",
    "size_hor": "ew-resize",
    "sb_v_double_arrow": "ns-resize",
    "size_ver": "ns-resize",
    "fd_double_arrow": "nesw-resize",
    "size_bdiag": "nesw-resize",
    "bd_double_arrow": "nwse-resize",
    "size_fdiag": "nwse-resize",
    "size_hor_cursors": "ew-resize",
    "top_side": "n-resize",
    "bottom_side": "s-resize",
    "right_side": "e-resize",
    "left_side": "w-resize",
    "top_right_corner": "ne-resize",
    "top_left_corner": "nw-resize",
    "bottom_right_corner": "se-resize",
    "bottom_left_corner": "sw-resize",
    "plus": "cell",
    "crossed_circle": "not-allowed",
    "question_arrow": "help",
    "hand": "pointer",
    "handpoint": "pointer",
    "X-cursor": "crosshair",
    "sb_left_arrow": "w-resize",
    "dnd-move": "move",
    "dnd-copy": "copy",
    "dnd-link": "alias",
    "dnd-none": "grabbing",
    "no_drop": "no-drop",
    "draggable": "grab",
    "pointer_link": "alias",
    "sb_up_arrow": "n-resize",
    "sb_down_arrow": "s-resize",
    # The rest of the names X11 hands out. An X client under XWayland gets these
    # straight from libXcursor, and a name this theme does not answer is a pointer
    # that changes shape mid-drag because the core X cursor took over.
    "cross": "crosshair",
    "target": "crosshair",
    "circle": "not-allowed",
    "left_arrow": "w-resize",
    "right_arrow": "e-resize",
    "up_arrow": "n-resize",
    "down_arrow": "s-resize",
    "sb_right_arrow": "e-resize",
    "based_arrow_up": "n-resize",
    "top_tee": "n-resize",
    "bottom_tee": "s-resize",
    "left_tee": "w-resize",
    "right_tee": "e-resize",
    "h_double_arrow": "ew-resize",
    "v_double_arrow": "ns-resize",
    "double_arrow": "ew-resize",
    "qdarrow": "nwse-resize",
    "qbarrow": "nesw-resize",
}
