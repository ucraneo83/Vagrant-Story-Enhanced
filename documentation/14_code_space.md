# Room for More Code (build 0.5.1)

_2026-12-22. No gameplay change from 0.5._

- The battle program now fills all memory up to the next overlay (`0x80068800`-`0x800F9800`): 290 sectors instead of 283.
- **Free: 14,832 bytes** (was 496). This is the hard limit for code that lives next to the battle program.
- On the disc it starts at sector 1093 instead of 1100, using 7 of 907 empty filler sectors in front of it. Its end does not move,
  so no other file moves. Two numbers in `loadBattlePrg` (start sector, size) are changed in SLUS (`psx/edit_data.py`).

## Evidence
| Test | Result |
|---|---|
| Whole disc compared with the original (`tests/check_disc.py`) | 288 of 319,151 sectors differ, all in SLUS, BATTLE.PRG, MENU1.PRG, the filler or the directory |
| All feature proofs (`tests/run_proofs.sh`) | all correct |
| Free space filled with a pattern and checked every 15 frames while playing | never overwritten |

The pattern test covered: new game, three main-menu screens (status, data, manual), five spells, the Break Arts menu, bat fights, and arrival in 14 rooms of
14 zones (12, 14, 16, 22, 25, 29, 31, 36, 40, 48, 50, 52, 54, 56), about 15-25 s each, some with several enemies or story scenes.
Not covered: saving and loading, workshops, most other menus, the ending, long sessions, real hardware.

## New test ability
`tests/scene_jump.lua` with `tests/doors.py` sends the script through a door to any of 366 real destinations. Bosses can now be tested directly.
Screenshots from it can contain story spoilers.
