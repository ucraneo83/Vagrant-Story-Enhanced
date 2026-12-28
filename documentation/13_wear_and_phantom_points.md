# A5: Slower Weapon Wear (build 0.5), and A7: Phantom Points, Measured

_2026-12-22._

## Wear in the original
- Each physical hit wears the attacker's weapon, the target's shield and the struck armor by the damage dealt. 100 points = 1 DP shown.
- Weapons on enemies have 64-280 DP (median 130); the starting sword has 126.
- Normal hits until fully worn (median, same-zone weapons, floor active): 729 at STR 100, 467 at 130, 224 at 160. Roughly 30-45 enemies.
- A fully worn weapon loses 25 points of its attack percentage.
- Workshop repair is free of items but takes 1 Phantom Point per DP restored, from each piece of equipment.

## A5, as built
Ashley's weapon wears 25% less per physical hit, with fractions carried over. Armor, shield and enemies are unchanged.
Code: `psx/enh/wear.c`, `ENH_WEAR_CUT`. This also offsets the extra wear from the damage floor and stronger Break Arts.

| Test | Result |
|---|---|
| Game's own code (`tests/test_wear.py`, 2 runs) | 6,000 of 6,000 each, 25.0% less |
| Same test on stock (control) | fails, as it should |
| Real chains on the first Bat, 440 damage dealt | stock 440 wear, 0.5: 330; Phantom Points gained are the same |
| All earlier features (`tests/run_proofs.sh`) | all correct |

Space: 1,248 bytes used, 496 left. Solved in 0.5.1, see `14_code_space.md`.

## A7: Phantom Points in the original
**Corrected by `23_phantom_point_drain.md` (built in 0.13):** the drain clock stops during attacks, so the drain in fights and the gain from
halving it are overstated in the table below. The real effect on hits is about 3-7%, not 6-17%.

- Gain: 1 per 10 damage dealt (rounded down per hit). Full PP adds 25 points to the attack percentage.
- Drain: 1 per 3 s while the weapon is drawn. **None while it is put away.** The game never explains this.
- Simulated fights (`tests/survey_pp.py`; 3.1 s per attack, taken from the scripted fights), average PP fill / average hit:

| | Stock drain | Half drain |
|---|---|---|
| STR 100, put away between fights | 14% / 17.6 | 55% / 19.9 |
| STR 100, kept drawn | 5% / 17.4 | 36% / 18.8 |
| STR 130, put away between fights | 58% / 32.4 | 71% / 34.4 |
| STR 130, kept drawn | 30% / 27.5 | 62% / 32.1 |
| STR 160, put away between fights | 77% / 59.0 | 80% / 63.8 |
| STR 160, kept drawn | 56% / 52.2 | 73% / 58.2 |

Finding: weak hits earn PP slower than it drains, so struggling players get the least from the system. Halving the drain for Ashley
raises average hits by about 8-17% if the weapon is kept drawn, 6-13% if not. It is another power increase on top of A1-A5.

The simulation repeats normal hits (some rows chains) against random enemies of one zone; real play will differ.
