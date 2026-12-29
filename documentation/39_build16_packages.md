# Build 16: system versions, packages and testing notes

The shared rules for PC programs (packages like Quintet Recomp's, a check of the needed system version, a flashing warning, testing notes) applied to this project.

## The Steam Deck program starts on older systems

Built on a new Linux, the program asked for glibc 2.38; the rule is 2.35. Fourteen functions caused it: `fmod`, `fmodf`, `strlcpy`, `strlcat`, `wcslcpy`, `wcslcat`
and eight number-reading functions that the new system headers rename (`__isoc23_...`). `pc/glibc_compat.c` defines all fourteen in the program itself and calls the
versions every glibc has. A header forced into every file, as other projects do it, would not have reached the libraries that are built once and kept (SDL, glslang).

`tests/glibc_compat_test.c` compares them with the system's own functions; without `glibc_compat.c` it fails. `tools/pc/check_glibc.sh` prints what a program asks for
and stops above glibc 2.35 or GLIBCXX 3.4.30; it refused the program from before this change.

The folder `lib` with this computer's C++ library is gone from the Deck package: that library needed glibc 2.38 itself, so it could never have helped an older system.

## The packages

| | |
|---|---|
| Steam Deck | `VagrantStoryEnhanced-SteamDeck.tar.gz` |
| Windows | `VagrantStoryEnhanced-Windows.tar.gz` (Windows 11 opens it itself, Windows 10 with `tar -xf` or 7-Zip; a `.zip` of 45,000 files was refused by the file store) |

Both unpack into the folder `VagrantStoryEnhanced`, not into one named after the system: updates are copied over the old folder, and Steam starts the folder it was
given first. `tools/pc/release.sh` now also stops when the program or the guide is not the newest build of the list, when a file is not part of the game, when this
computer's user name is in a text file, or when the glibc check fails. The archives carry no owner names. (Build 15 for Windows carried `speedtest_result.txt`, a scratch file of this computer.)

New in the package: a warning about flashing light at the top of the guide, how far each version is tested, and `TESTING.md`, a list of things to try.
