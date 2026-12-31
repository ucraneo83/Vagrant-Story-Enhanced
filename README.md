# Vagrant Story Enhanced

A balance and quality-of-life patch for *Vagrant Story* (PlayStation, USA, SLUS-01040), and the same changes for the native PC version rood-boi.

**You need your own disc.** This repository contains no game data: no disc, no BIOS, no pictures, no built PC version. It is a fan project and is not
connected with or approved by Square Enix. *Vagrant Story* and everything in it belongs to its owners.

## AI disclosure

What this project adds was written with Claude, an AI model from Anthropic, under the maintainer's supervision.

## The PlayStation patch
Build 0.14, for a real console, a phone or an emulator: **[releases/README.md](releases/README.md)** lists every change and says how to apply it.

- Ashley's hits do at least 10% of their power instead of 1 to 5, and the targeting screen says why a hit is weak.
- Slower RISK, slower weapon wear, a slightly wider button window for chains, cheaper and stronger Break Arts.
- Quick weapon switch, comparison in the equipment lists, a preview in the workshop, a right-stick camera.
- Immunities, enemy damage and bosses are unchanged.

## The PC version
`pc/` holds our changes for [rood-boi](https://github.com/noprompt/rood-boi), a native PC version of the game: the balance changes above, each with a switch,
and a remastered look with one switch. Only the source is here. **Please do not publish a built version: it contains text made from the disc.**
To build it for yourself on Linux or in WSL:

1. Put this repository at `~/VagrantStoryEnhanced`, or set `VSE` to its folder.
2. `tools/pc/setup.sh` fetches rood-boi and the compilers; your disc goes to `game/Vagrant Story (USA).bin`.
3. `tools/pc/build_linux.sh` builds the Linux version (Steam Deck), `tools/pc/build.sh` the Windows one.

The scripts were written for one computer and have not been tried on another. [Player's guide](pc/README_PLAY.txt)

## What was tested
- The patch: proofs on the game's own machine code (`tests/run_proofs.sh`) and scripted play in PCSX-Redux. See [releases/TESTING.md](releases/TESTING.md).
- The PC version, build 20: 26 automatic tests, the settings and the start screen tried in the game, and before and after pictures of what changed. With build 17 scripts played the main story from New Game to the credits, with God mode on and with help
  where they could not pass a jump or a puzzle, and entered 333 of 364 optional rooms ([document 41](documentation/41_playthroughs_build_17.md)); the pictures of the story and of 281 rooms were looked at. A second game and
  normal difficulty have not been played through.

`documentation/` has one page per change with measurements, limits and what was not tested. **Some pages and tests give away the story.**

## How it was made
The code this project adds was built with Claude, from Anthropic, under the maintainer's supervision. The code this project adds may be used by asking for
permission and quoting the source. See [LICENSE.md](LICENSE.md).

Built on [rood-reverse](https://github.com/ser-pounce/rood-reverse), a decompilation of the game (CC0), and, for PC, on
[rood-boi](https://github.com/noprompt/rood-boi) (CC0). Both are other people's work, with thanks. The fine textures follow EASU of AMD FidelityFX Super
Resolution 1.0 (MIT, [licence](pc/licenses/fsr1.txt)).
