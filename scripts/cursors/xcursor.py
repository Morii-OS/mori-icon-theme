# SPDX-FileCopyrightText: 2026 Mori OS contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The XCursor file format, written without libXcursor.

A cursor file is a header, one table entry per image, and then the images:
32-bit premultiplied ARGB, little-endian, each with a hotspot and a frame
delay. More than one entry names the same nominal size, which is how an
animated cursor is stored; the images of one size need not be square, because
a pointer is taller than it is wide. The nominal size is the size the cursor
was asked for, not the size of the pixels around it.

Mori's compositor reads these files itself (cursor/theme.cpp in
mori-compositor) and libXcursor reads them for an X11 application, which is
why every cursor is written twice over: once under the name the desktop asks
for and once under the name X11 has always used.
"""

from __future__ import annotations

import struct

FILE_MAGIC = 0x72756358  # "Xcur"
FILE_VERSION = 0x00010000
IMAGE_TYPE = 0xFFFD0002
FILE_HEADER = 16
IMAGE_HEADER = 36
IMAGE_VERSION = 1


class Image:
    """One frame of one nominal size."""

    def __init__(self, nominal: int, width: int, height: int, hot: tuple[int, int], delay: int,
                 pixels: bytes):
        if len(pixels) != width * height * 4:
            raise ValueError("%d pixels for a %dx%d image" % (len(pixels), width, height))
        if not 0 <= hot[0] < width or not 0 <= hot[1] < height:
            raise ValueError("hotspot %s outside a %dx%d image" % (str(hot), width, height))
        self.nominal = nominal
        self.width = width
        self.height = height
        self.hot = hot
        self.delay = delay
        self.pixels = pixels

    def encoded(self) -> bytes:
        return struct.pack(
            "<9I",
            IMAGE_HEADER,
            IMAGE_TYPE,
            self.nominal,
            IMAGE_VERSION,
            self.width,
            self.height,
            self.hot[0],
            self.hot[1],
            self.delay,
        ) + self.pixels


def write(frames: list[Image], path: str) -> None:
    """Writes every frame, in order, as one cursor file."""
    body = bytearray()
    offsets = []
    for image in frames:
        offsets.append(FILE_HEADER + 12 * len(frames) + len(body))
        body += image.encoded()

    out = bytearray(struct.pack("<4I", FILE_MAGIC, FILE_HEADER, FILE_VERSION, len(frames)))
    for image, offset in zip(frames, offsets):
        out += struct.pack("<3I", IMAGE_TYPE, image.nominal, offset)
    out += body
    with open(path, "wb") as file:
        file.write(out)


def read(data: bytes) -> list[Image]:
    """Every frame in a file; used by the checker, which re-reads what was written."""
    magic, header, _, count = struct.unpack_from("<4I", data, 0)
    if magic != FILE_MAGIC:
        raise ValueError("not an XCursor file")
    if header < 16 or header + 12 * count > len(data):
        raise ValueError("header of %d entries does not fit" % count)
    frames: list[Image] = []
    for index in range(count):
        kind, size, offset = struct.unpack_from("<3I", data, header + 12 * index)
        if kind != IMAGE_TYPE:
            raise ValueError("table entry %d is of type %08x" % (index, kind))
        chunk, _, nominal, _, width, height, xhot, yhot, delay = struct.unpack_from("<9I", data, offset)
        if chunk != IMAGE_HEADER:
            raise ValueError("table entry %d points at a chunk header of %d" % (index, chunk))
        if nominal != size:
            raise ValueError("table entry %d says %d, its image says %d" % (index, size, nominal))
        start = offset + IMAGE_HEADER
        pixels = data[start:start + width * height * 4]
        if len(pixels) != width * height * 4:
            raise ValueError("the image of table entry %d is cut short" % index)
        frames.append(Image(nominal, width, height, (xhot, yhot), delay, pixels))
    return frames
