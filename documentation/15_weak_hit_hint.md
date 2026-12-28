# B1: Weak-Hit Hint (build 0.6)

_2026-12-22. Code: `psx/enh/hint.c`; settings `ENH_HINT`, `ENH_HINT_MIN_CUT`._

The targeting screen adds a reason after the expected damage when defense cancels the hit, i.e. exactly when the 10% floor steps in:

| Text | Meaning | What to do |
|---|---|---|
| `RESISTS PHY` (or AIR, FIR, ERT, WAT, LIT, DRK) | the body part, its armor or the shield resists the hit's affinity | other affinity or body part |
| `RESISTS EGD` (or BLN, PRC) | same for the damage type | other weapon type or body part |
| `IMMUNE TO ...` | intended immunity: resistance 100, no floor | must change affinity, type or part |
| `WORN WEAPON` | wear is the largest single cause | repair |
| `TOUGH` | no single cause costs 8% of attack or more | more strength, buffs, Break Arts |

The largest cause is named. It is found by asking the game's own damage function what the hit would do without each cause. The stats
changed for that question are put back at once.

Only for Ashley's physical attacks and Break Arts on actors. Spells, chests and doors keep the stock text.
It tells you a little that the Analyze spell would otherwise show, but only for hits that are failing.

## Evidence
| Test | Result |
|---|---|
| Random cases on the game's own code: right cause, no other memory changed, text fits (`tests/test_hint.py`, 3 runs) | 1,000 of 1,000 each |
| Earlier features (`tests/run_proofs.sh`) | all correct |
| In game, first Bat, resistances set by the harness: all five kinds of text | correct, centered, stats identical before and after |

Longest text seen: 67 of 100 bytes with a 4-letter part name; the longest enemy names would reach about 86.
Not seen in game yet: enemies with their natural resistances, multi-target Break Arts.
Space: 2,816 bytes used in total, 13,264 left.
