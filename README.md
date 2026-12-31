# Mori Icon Theme

The icon theme of the Mori desktop: 2,242 scalable icons in the styles the desktop uses, plus the compatibility links that make it selectable under the names other software expects. 89 of them — every application, device, folder and file icon the Mori desktop shows — are drawn from geometry in `scripts/icons/` and tested in CI.

## Build and install

```sh
cmake -S . -B build
sudo cmake --install build
```

The theme installs as `Cutefish` under `/usr/share/icons`; set
`CMAKE_INSTALL_PREFIX` to choose another prefix.

## Icons that are drawn

The application, device, folder and file icons the Mori desktop shows are
geometry, not photographs. Every one of them was a bitmap pasted into an SVG —
a 251 px picture inside a file whose directory was called `scalable` — so a dock
made bigger showed a blur, no colour could be changed without repainting the
picture, and four of Mori's own applications (`Files`, `Terminal`, `Calculator`,
`Calendar`) had no icon at all, because the theme named them `file-manager`,
`terminal`, `calc` and `calendar` while their `.desktop` files asked for
`system-file-manager`, `utilities-terminal`, `accessories-calculator` and
`office-calendar`. They wore whatever else was installed.

`scripts/icons/` is the source of the set now:

- `plate.py` — the grid. One 64-unit canvas, the theme's own superellipse plate — one
  continuous curvature rather than a rectangle with four identical corners — one safe
  square a glyph has to live inside, one stroke weight, one corner radius, nine plate
  hues, and a rule that picks a glyph's colour from the plate's luminance rather than by
  hand. A plate is lit: lifted at its top edge, settled at its bottom, with a rim and a
  shade stroke. Those three gradients are the only gradients the theme allows, and every
  stop in them is the plate's own one colour with its lightness moved, so anything that
  re-colours the theme can recompute them. The tone bands stay inside the plate's margin,
  which means a glyph always stands on the plate's true colour and the contrast rule is
  measured where the glyph actually is.
- `glyphs.py` — the tiles. Every application icon, named by what software asks
  for; where two names mean one application, one glyph is drawn and given both
  names.
- `objects.py` — what is not a tile: folders, machines and sheets of paper, in
  the theme's existing colours flattened to solid fills.

```sh
python3 scripts/render-icons.py --out src --sheet /tmp/icons.png
python3 scripts/check-icons.py
```

The rendered SVGs are committed, because an installed desktop must not need
librsvg to show an icon. `check-icons.py` is what keeps them honest: it fails if
a name the Mori desktop asks for resolves to nothing, if a bitmap or an external
reference comes back into a drawn icon, if a gradient appears anywhere an app
tile has no business painting one or a tile's gradient says anything other than
what `plate.py` would have written for its colour, if a path leaves its 64-unit
canvas, if an app glyph clears less than 4.5:1 against its own plate at the
settled bottom tone as well as at its middle, or if a plate-free object has no
colour that survives both the light and the dark desktop. A second test runs
`render-icons.py --check`, which fails if a committed icon no longer matches the
geometry that is meant to produce it. Both are registered as CTest cases.

Three files are exempt and say so in the script: `firefox.svg`, `chromium.svg`
and `google-chrome.svg`. Those are other projects' marks, and redrawing them from
memory would be a worse icon and a trademark problem at once.

The `-symbolic` glyphs are a separate matter and are not drawn from this geometry.
They are 16 px outlines in `*/symbolic/` directories, written by hand in the
desktop's existing style with a `current-color-scheme` block, and the shell draws
them as a silhouette in whatever colour its surface needs. The top bar looks each
one up by name — `network-wired-symbolic`, `bluetooth-symbolic`,
`bluetooth-disabled-symbolic`, `audio-volume-*-symbolic` — so a name the theme
does not answer is a hole in the bar rather than a fallback the user never
notices, and those names are in `check-icons.py` for that reason. A disabled
state is the enabled glyph at 35 % with a stroke across it, which is how the
theme already says "muted" for the microphone.

## Pointer shapes

Alongside the icons this repository carries Mori's cursor themes: `Mori` for the
light desktop and `Mori-dark` for the dark one, installed as `/usr/share/icons/Mori`
and `/usr/share/icons/Mori-dark`, which is where libXcursor and the compositor look.

Both tones are one set of shapes drawn in two colours, so switching the theme
changes what the pointer is made of and not where it points. Every shape is
packed at 22, 24, 32, 48 and 64 px into one file each — the sizes the desktop
asks for once the display's scale is applied — with the hotspot at the tip of the
pointer rather than at a corner of its picture. `wait` and `progress` are six
frames apiece, so the busy ring turns instead of stepping.

The names are the other half of a cursor theme, and they are asserted rather than
assumed. The compositor asks for its own shape names and falls back through the
X11 ones (`left_ptr`, `hand2`, `xterm`, `watch`, `fleur`, `top_side`,
`sb_h_double_arrow`, …), which it looks up in this theme before falling back to
`default` and Adwaita; an X11 client under XWayland gets the same names straight
from libXcursor. So `check-cursors.py` carries the whole list, and 1.4.1 filled
the holes in it: `right_ptr` — the same pointer mirrored, with its tip mirrored
with it — `cross`, `target`, `circle`, `left_arrow`, `right_arrow`, `up_arrow`,
`down_arrow`, `sb_right_arrow`, `based_arrow_up`, the four tees, the double-arrow
names and the quarter-diagonal arrows. A name this theme does not answer is not a
missing icon in a launcher; it is a pointer that changes shape halfway through a
drag because the core X cursor took over.

The shapes are geometry, not pictures. `scripts/cursors/shapes.py` describes
them on a 32-unit grid, `scripts/cursors/xcursor.py` writes the file format
without libXcursor, and `scripts/render-cursors.py` turns one into the other:

```sh
python3 scripts/render-cursors.py --out cursors --sheet /tmp/cursors.png
python3 scripts/check-cursors.py
```

The rendered files are committed, because an installed desktop must not need
librsvg to show a pointer. `check-cursors.py` is what keeps them honest: it
re-reads every file and fails if a shape the compositor names is missing, if a
file holds none of the sizes, if a hotspot falls outside its picture, if a
picture is blank or not premultiplied, if the two tones have drifted apart, or
if an alias is no longer the pixels of the shape it stands for. CMake registers
it as a test, so it runs in CI with the build.

## Part of Mori OS

Mori OS is a personal Linux distribution for people at home on a Mac. Its desktop
is derived from the [Cutefish](https://github.com/cutefishos) desktop, and this
repository is Mori's copy of
[`cutefishos/icons`](https://github.com/cutefishos/icons).

**Naming.** The installed theme keeps the directory and the `Name=Cutefish` entry it was released with, because a session's icon theme is chosen by that name and the settings files people already have hold it. `links/` is 1,424 symlinks, so an application asking for another theme's names still finds icons.

**Provenance.** No commit was rewritten and no licence header was changed during
the migration, so `git log` and `git blame` in this repository still name the
original authors. The licence terms of each component and the record of what Mori
is built on live in
[`mori-os`](https://github.com/Morii-OS/mori-os) — see
[docs/architecture.md](https://github.com/Morii-OS/mori-os/blob/main/docs/architecture.md)
for how the pieces fit.

**Build.** Mori's continuous integration - the reusable workflows in
[`Morii-OS/.github`](https://github.com/Morii-OS/.github) - configures, builds and
packages this repository on every push and pull request, and runs three CTest
cases in the same job: the pointer shapes, the drawn icons, and the committed
icons against the geometry that produces them.

**Status.** Mori CI builds it on every push and pull request and runs the three
tests above, so a green job says the pointers are usable and the drawn icons are
vector, named, on-canvas and readable on both grounds. The several hundred legacy
mimetype and device icons inherited from the desktop this one forked are not
redrawn yet and are not covered by those rules. Mori publishes no download
yet - no APT repository, no signing key of its own, no ISO to install from - so the
way to use it is to build it from source.

**Contributing.** [How to send a change](https://github.com/Morii-OS/.github/blob/main/CONTRIBUTING.md) - [build guide](https://github.com/Morii-OS/mori-os/blob/main/docs/building.md) - [where to ask](https://github.com/Morii-OS/.github/blob/main/SUPPORT.md)

## License

GPL-3.0; see [LICENSE](LICENSE). Derived from [Colloid-icon-theme](https://github.com/vinceliuice/Colloid-icon-theme), which is GPL-3.0 as well, so the terms carry through without conflict.
