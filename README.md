# Mori Icon Theme

The icon theme of the Mori desktop: 2,242 scalable icons in the styles the desktop uses, plus the compatibility links that make it selectable under the names other software expects.

## Build and install

```sh
cmake -S . -B build
sudo cmake --install build
```

The theme installs as `Cutefish` under `/usr/share/icons`; set
`CMAKE_INSTALL_PREFIX` to choose another prefix.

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
packages this repository on every push and pull request. It runs no test suite,
because this repository has none: what it ships is data, and a validation job for
that data is still to be written.

**Status.** Mori CI builds it on every push and pull request; the repository carries no test suite, so CI reports it compiled rather than tested. Mori publishes no download yet - no APT repository, no signing key of its own, no ISO to install from - so the way to use it is to build it from source.

**Contributing.** [How to send a change](https://github.com/Morii-OS/.github/blob/main/CONTRIBUTING.md) - [build guide](https://github.com/Morii-OS/mori-os/blob/main/docs/building.md) - [where to ask](https://github.com/Morii-OS/.github/blob/main/SUPPORT.md)

## License

GPL-3.0; see [LICENSE](LICENSE). Derived from [Colloid-icon-theme](https://github.com/vinceliuice/Colloid-icon-theme), which is GPL-3.0 as well, so the terms carry through without conflict.
