# Mori Icon Theme

The icon theme of the Mori desktop: 2,242 scalable icons in the styles the desktop uses, plus the compatibility links that make it selectable under the names other software expects.

## Build and install

```sh
cmake -S . -B build
sudo cmake --install build
```

The theme installs as `Cutefish` under `/usr/share/icons`; set
`CMAKE_INSTALL_PREFIX` to choose another prefix.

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
packages this repository on every push and pull request. The icons themselves are
still unvalidated data; the pointer shapes under `cursors/` are not, and their
check runs as a CTest case in the same job.

**Status.** Mori CI builds it on every push and pull request, and runs the cursor
check as its one test suite; the icons carry no test of their own yet, so a green
job says the pointers are usable and the icons compiled. Mori publishes no download
yet - no APT repository, no signing key of its own, no ISO to install from - so the
way to use it is to build it from source.

**Contributing.** [How to send a change](https://github.com/Morii-OS/.github/blob/main/CONTRIBUTING.md) - [build guide](https://github.com/Morii-OS/mori-os/blob/main/docs/building.md) - [where to ask](https://github.com/Morii-OS/.github/blob/main/SUPPORT.md)

## License

GPL-3.0; see [LICENSE](LICENSE). Derived from [Colloid-icon-theme](https://github.com/vinceliuice/Colloid-icon-theme), which is GPL-3.0 as well, so the terms carry through without conflict.
