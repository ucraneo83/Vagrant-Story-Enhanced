# A1: Damage Floor (build 0.1)

_2026-12-22. 10% chosen by the project owner. Code: `psx/enh/floor.c`, `floor.s`; settings: `psx/enh/config.h`; build: `psx/build.sh`._

## Rule
When Ashley makes a physical hit, `attack - defense` cannot go below 10% of attack.
Then the stock steps follow unchanged: +/-5% gems, +1..5 random, right-arm penalty, double-damage roll.
Not applied when: an enemy attacks; the hit is magic; or the limb's resistance to the hit's type or affinity is 100 or more.

100 is how the game marks intended immunity: Ifrit (fire), Marid (water), Djinn (air), Dao (earth), Nightmare (dark), and the Dummy.
Break Arts and any other action that uses the same damage function get the floor too, on their own attack value.

## How it is hooked
One `jal` at `0x8008187C` is redirected to new code at `0x800F5930`. 272 bytes added, 1,472 left. No existing code moves.

## Evidence
| Test | Result |
|---|---|
| Real machine code, random inputs incl. gems, arm penalty, immunities, enemy attackers (`tests/test_floor.py`) | 6,000 of 6,000 correct |
| Same test on the stock program (control) | fails, as it should |
| Bat as found, stock vs enhanced | same hits: 55 55 56 54 108 56 |
| Bat resistance forced to 90 | stock 5 5 5 3 4, enhanced 16 16 16 14 26 |
| Bat resistance forced to 100 | both 5 5 5 3 4 |
| Bat's hits on Ashley | same on both discs in all runs |
| Patch applied to the original disc | gives the tested build, SHA1 `5bf38e17e69f5890834e29ceec7d6a698bf208c5` |

Bat runs: HP pinned at 999 and resistance set by the harness; everything else is the game.

## Effect on all placed enemies (basic attack)
| | STR | Hits raised | Average hit |
|---|---|---|---|
| Zone 9, starting weapon | 100 | 49% | 16.4 -> 20.4 |
| | 130 | 0% | unchanged |
| All zones, same-zone weapons | 100 | 85% | 7.0 -> 17.2 |
| | 130 | 57% | 20.1 -> 28.4 |
| | 160 | 35% | 42.1 -> 46.7 |

Zone 9 is touched more than doc 08 implied: hits that did a little (1-10) are lifted too, not just cancelled ones.

## Known side effects and open points
- Weapon wear and Phantom Points gained both scale with damage dealt, so raised hits wear and charge slightly more.
- Not played: anything past the first Bat. Bosses, Break Arts, chains and total fight length still need play-testing.
- Other emulators and real hardware not tested.
