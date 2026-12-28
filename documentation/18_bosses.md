# Boss Comparison: Original vs 0.9

_2026-12-22. Tools: `tests/boss_calc.py`, `tests/scene_peek.lua`, `tests/scene_boss.lua`._

## Method
Hits needed for 19 bosses from their real stats, on the best body part, with all 89 weapons that enemies carry:
"good" = 90th percentile weapon against that boss, "poor" = 25th percentile. Misses, magic, buffs, gems and boss healing are not counted.

## Normal attacks at STR 130, original -> 0.9
| Boss | HP | Good weapon | Poor weapon |
|---|---|---|---|
| Dullahan | 185 | 3 -> 3 | 6 -> 6 |
| Minotaur | 278 | 3 -> 3 | 4 -> 4 |
| Golem | 240 | 5 -> 5 | 15 -> 15 |
| Dragon | 480 | 8 -> 8 | 19 -> 19 |
| Duane | 265 | 4 -> 4 | 9 -> 9 |
| Grissom | 280 | 6 -> 6 | 28 -> 17 |
| Dark Crusader | 380 | 11 -> 11 | 127 -> 23 |
| Rosencrantz | 480 | 14 -> 14 | 160 -> 29 |
| Kali | 500 | 15 -> 15 | 167 -> 30 |
| Neesa | 450 | 9 -> 9 | 33 -> 27 |
| Tieger | 540 | 22 -> 22 | 180 -> 27 |
| Giant Crab | 420 | 23 -> 21 | 140 -> 24 |
| Arch Dragon | 790 | 66 -> 40 | 264 -> 44 |
| Iron Crab | 375 | 125 -> 19 | 125 -> 19 |
| Nightmare | 500 | 167 -> 27 | 167 -> 27 |
| Damascus Crab | 500 | 167 -> 25 | 167 -> 25 |
| Guildenstern | 540 | 180 -> 32 | 180 -> 27 |
| Asura | 999 | 333 -> 50 | 333 -> 50 |
(Lizardman: unchanged.) At STR 150 a good weapon gives the same number on both versions for all but Iron Crab, Nightmare, Damascus Crab and Asura.

## Reading it
1. **With a suitable weapon most boss fights are the same length as before.** The floor does not touch them.
2. **With an unsuitable weapon** a hopeless fight becomes a long one: still about 2-3 times as many hits as with a good one in most cases.
3. A few armored bosses (Iron Crab, Nightmare, Damascus Crab, Guildenstern, Asura) resist nearly every plain weapon at STR 130.
   There "good" and "poor" are alike in 0.9: the floor flattens weapon choice. Magic, buffs and affinity-raised gear are still far better.
4. **Tier 4 Break Arts are the one to watch.** At STR 150 with a good weapon: Rosencrantz 4 uses (300 HP) -> 3 (165 HP),
   Kali 5 (375) -> 3 (165), Neesa 5 (375) -> 3 (165), Guildenstern 7 (525) -> 4 (220). They need 340-485 weapon points, so not early on.
   If play confirms it: lower `ENH_ART_POWER` tier 4 from 7 to 5.

## Checked in the game (starting sword, STR 120, HP and reach set by the harness)
| Boss | Original | 0.9 |
|---|---|---|
| Kali, preview for all 6 body parts | 0 | 13 |
| Damascus Crab, preview for all 6 body parts | 0 | 13 |
| Dullahan, preview | not read | 13-18 |
| Dullahan, partial fight at STR 110 | 7 hits, 31 damage | 5 hits, 73 damage |

No boss was beaten from start to finish: bosses interrupt the script's attacks. Minotaur, Golem, Rosencrantz and Dragon could not be reached properly.
Boss damage to Ashley is stock in all versions.
