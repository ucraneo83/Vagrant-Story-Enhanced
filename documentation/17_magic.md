# A6: Magic, Measured; Hint (0.8) and Minimum (0.9)

_2026-12-22. Tools: `tests/magic.py`, `tests/test_magic.py`, `tests/scene_spellhint.lua`._

## How attack magic works
Same subtraction as physical hits, with INT: attack from INT, weapon INT and the weapon's affinity to the spell's element (divided by 4),
minus defense from the target's INT with the full weight of its affinity resistance. No double-damage roll.
Hit chance: AGI difference + 130 - MP cost. A 25 MP spell starts at 105%, a 60 MP spell at 70%.
The model equals the game's code in 2,000 of 2,000 random cases.

## Against every placed enemy (stock damage, same-zone weapons)
"Cancelled" = defense >= attack, 1-5 damage left. Best limb for single-target spells, average limb for area spells. Median enemy INT is 125.

| Spells | MP | INT 100: cancelled / avg | INT 130 | INT 160 |
|---|---|---|---|---|
| Single target (Fireball and the like, x1.4 power) | 25-28 | 40-55% / 27-36 | 4-20% / 54-67 | 0-2% / 94-110 |
| Area level 1-3 (Explosion and the like, x1.0) | 36-54 | 70-80% / 10-16 | 47-65% / 18-25 | 15-35% / 33-44 |
| Area level 4 (x1.1) | 60 | 64-76% / 12-18 | 42-55% / 23-33 | 0-23% / 45-57 |
| Drain Heart (x1.0) | 12 | 72% / 14 | 57% / 24 | 31% / 41 |

- Single-target spells are fine once INT keeps up.
- Area levels 1, 2 and 3 have the SAME power. Higher levels only cover more ground, cost more and miss more.
- Not judged by numbers: buffs, debuffs, healing, utility.

## Built in 0.8 (no balance change)
- The weak-hit hint now covers damage spells (`RESISTS FIR`, `IMMUNE TO FIR`, `WORN WEAPON`, `TOUGH`).
- Spell damage itself equals stock in 1,500 of 1,500 cases. Hint: 1,000 of 1,000. Everything earlier still passes.

## Built in 0.9: 10% minimum for Ashley's spells
Approved by the project owner. `ENH_MAGIC_FLOOR_PERCENT 10`; same rule as physical hits: Ashley only, never at resistance 100.

| Test | Result |
|---|---|
| Game's own code, both sides, immunities (`tests/test_magic.py`) | 2,000 of 2,000; the stock program fails, as it should |
| All other features (`tests/run_proofs.sh`) | all correct |

Real Fireball on the first Bat (INT and resistance set by the harness in the last two rows):

| Bat | Stock | 0.9 |
|---|---|---|
| As found | 109 | 109 |
| INT 125, fire resistance 70 | 5 | 19 |
| INT 125, fire resistance 100 (immune) | 5 | 5 |

Expected averages at INT 130: single target about +2-4, area level 1 22 -> 31, Drain Heart 24 -> 32.
Drain Heart heals by the damage dealt, so its healing rises too.
Not changed: area levels 1-3 still share the same power.
Space: 5,856 bytes used, 10,224 left.
