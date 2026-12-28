# Vagrant Story Enhanced: what was tested

**For testers:** apply `vs-enhanced.xdelta` to your own original disc (steps in the README). Worth trying: weapon switch (hold L2, tap R1 or L1), the notes in the
targeting sphere, equipment comparison, workshop preview, long chains, right-stick camera. Please note the room and what you were doing if something looks wrong,
and load memory card saves, not save states of an older build.

Build 0.14, 2026-12-23. Patch result SHA1 `1ebc02a71f5cb64ff4a8ecb521bfe8b8fc08baed`. Details: one page per change in `documentation/`.

## On the game's own machine code (`tests/run_proofs.sh 141`)
| Change | Cases | Result |
|---|---|---|
| Damage minimum 10% (normal attacks, spells) | 1,500 + 2,000 | all correct; immunity and enemies unchanged |
| RISK -20% | 3,238 | all correct |
| Chain window | 20,992 | all correct |
| Break Arts prices / power | 8,160 / 4,000 | all correct; bosses that share them unchanged |
| Weapon wear -25% | 6,000 | all correct |
| Phantom Point drain -50% | 250 fights | all correct; only Ashley's points differ |
| Weak-hit hints | 1,000 | all correct |
| SAME BUTTON! message | 2,500 | all correct; no press judged differently |
| Processor timing traps in added code | 2,580 instructions | none |

## In the emulator (PCSX-Redux, scripted)
New game to the first fights, weapon switch (all 9 classes), equipment comparison (weapon, shield, armor, accessory), crafting preview (blades, shields, armor,
both orders), chains, spells, right-stick camera, the two soldiers after the Guildenstern scene, loading a save made on the original disc.

## By play (DuckStation on a phone)
Start to past the Minotaur. 0.13 froze once in the targeting sphere; not since 0.14 (cause not proven). Camera: "flawless".

## Not tested
Real console, Easy mode, late game, bosses after the Minotaur, very long sessions, saving on Enhanced and loading on the original disc.
How often each enemy appears was miscounted in the early surveys (doc 25), so some averages there need redoing.

## PC version (Windows and Steam Deck, 2026-12-23)
Not in this folder: the program contains text from the disc and may not be shared.
All battle changes and help features of 0.14 are in, each with its switch; plus a remastered look (wide picture, high resolution, new light, menus and
fonts) with one switch back to the original look.
- Hits, spells, action costs, wear and the weak-hit notes give the same numbers and words as the PSX programs, our changes off and on: 0 different.
- Every room that can be entered was entered with its enemies (364): no stop. An hour of random play: no crash, no freeze.
- Save on a circle, quit, start, load: the same. Sound recorded. Ending and credits run.
- Full speed on a GTX 1650 at 1080p with the default quality.
Not tested: a real Steam Deck, a real gamepad, the story from start to end.
