# Combat Measurements

_2026-12-22. SLUS-01040, stock game._

## 1. First fight, scripted
From a new game the script walks two rooms to zone 9, map 3 and fights the first Bat.

| Attacker -> target | Attack | Defense | Damage seen |
|---|---|---|---|
| Ashley (starting weapon) -> Bat body | 114 | 64 | 51, 51, 108 (double-damage roll) |
| Bat -> Ashley limb 1 | 96 | 85 | 28 (double-damage roll) |
| Bat -> Ashley limb 3 | 96 | 89 | 12 (double-damage roll) |

The first 51 killed the Bat outright. For the later hits HP was pinned at 999 by the harness; HP is not in the formula.
Only a handful of real hits were collected, against one enemy type.

## 2. The formula is right
- 30 of 30 damage calls in the running game match `tests/check_model.py`.
- 2,000 of 2,000 random stat sets match the game's own machine code (`tests/fuzz_damage.py`, run in `tests/mips.py`).
  Not covered there: the +/-5% gem step and the random part.

## 3. Every enemy placed on the disc
43 zones, 207 enemy records, 979 placements (read from the disc with `tests/survey.py`, not included).
Raw records are converted by the game's own routines; spot checks against live memory (zone 9 spawns, Bat) agree.
"Cancelled" = attack <= defense, so only the random 1-5 is left. Basic attack, target RISK 0, no Phantom Points, full durability.
"Same-zone weapons" = weapons carried by enemies of that zone, standing in for reasonable gear.

| Loadout | Ashley STR | Limb hits cancelled | Enemies where even the best limb is cancelled |
|---|---|---|---|
| Starting weapon, wine cellar zone (9) | 100 | 20.6% | 0% |
| Same-zone weapons, all zones | 100 | 75.2% | 65.8% |
| | 115 | 58.1% | 47.3% |
| | 130 | 46.9% | 33.0% |

What drives it (limb hits cancelled):

| | STR 100 | 130 | 160 | 200 |
|---|---|---|---|---|
| Stock | 75.2% | 46.9% | 13.4% | 0.8% |
| Full Phantom Points | 48.0% | 11.0% | 0.6% | 0.0% |
| Positive limb resistances x0.7 | 62.9% | 29.3% | 1.7% | 0.0% |
| Positive limb resistances x0.5 | 52.7% | 11.2% | 0.4% | 0.0% |
| No type (blunt/edged/piercing) resistance | 62.1% | 37.9% | 4.1% | 0.0% |
| No affinity resistance | 36.1% | 3.7% | 0.0% | 0.0% |

Removing ALL negative weapon affinities changes 75.2% to 75.0%: the original A1 idea would have done nothing.

## 4. What it means
1. Early game is fine; leave zone 9 alone.
2. Limb **affinity** resistance is the main cause, more than blunt/edged/piercing.
3. A small STR change swings the result hugely, because damage is a difference of two similar numbers.
   So a flat bonus would break late game; a floor or a softer curve would not.
4. Proposal for A1: a floor for weak hits, as a share of attack, that fades out as attack rises above defense. Test it with
   the same fuzz and survey tools, then on the fight. The share is a design choice.

## Limits
- Ashley's real STR at each point of the game is unknown, so the STR 100 row overstates late zones. Read the columns as a range.
- Upgraded gear, gems, spells that add affinity, chains and Break Arts are not included; all of them help the player.
- Special immunities have not been separated from ordinary high resistance yet. The floor must not break them.

## Run it (WSL, states in `~/vs/states`)
    P=~/VagrantStoryEnhanced
    bash $P/tests/play.sh explore ~/vs/states/start.sst $P/tests/scene_explore.lua
    VS_HITLOG=$P/tests/hitlog.lua VS_FLAGS="-interpreter -debugger" bash $P/tests/play.sh fight2 ~/vs/states/enemy.sst $P/tests/scene_fight2.lua
    python3 $P/tests/fuzz_damage.py ~/vs/states/ram.bin 500 1
    python3 $P/tests/survey.py ~/vs/states/ram.bin ~/vs/rood-reverse/data ~/vs/rood-reverse/build/src/include/lbas.h enemy_stats.csv
