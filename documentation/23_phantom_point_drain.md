# A7: Slower Phantom Point Drain (build 0.13)

_2026-12-22. Code: `psx/enh/drain.S`; setting `ENH_PP_DRAIN_CUT` (50 = half, 0 = original)._

**Rule:** the weapon and shield Ashley holds drawn lose Phantom Points half as fast. Points gained, the maximum, repair prices and enemies are
unchanged. Nothing drains while the weapon is put away, as in the original.

## Corrected finding
The drain clock (720 ticks, one drain every 180) **stops while anyone attacks**. The estimate in `13_wear_and_phantom_points.md` had it running all
the time and overstated both the drain in fights and the effect of halving it.

| 60 s with the weapon drawn, emulator | Original | 0.13 |
|---|---|---|
| Alone in a room (clock runs all the time) | 20 points | 10 |
| A Bat attacking (clock ran 40% of the time) | 8 | 4 |
| Weapon put away (18 s) | 0 | 0 |
| Attacking without a pause (`scene_attackclock.lua`) | clock runs 11% of the time, 0.44 s per hit | same |

So most points are lost while walking around with the weapon out, not in the fight.

## Effect on power (`tests/survey_pp.py` with `PP_RUN=0.14`): average PP fill / average hit
| | Original drain | Half drain | Hits |
|---|---|---|---|
| STR 100, kept drawn | 44% / 19.3 | 61% / 20.2 | +5% |
| STR 130, kept drawn | 59% / 32.5 | 71% / 33.6 | +3% |
| STR 160, kept drawn | 68% / 57.9 | 76% / 59.8 | +3% |
| Same with 4-hit chains | 50-78% | 63-84% | +3 to +7% |
| Put away between fights | 70-83% | 71-83% | about the same (within the noise) |

A simulation of repeated hits on random enemies of one zone; real play will differ. The Bat fights that give the clock share are one early enemy.

## Evidence
| Test | Result |
|---|---|
| Game's own timed function for all actors, random fights (`tests/test_pp.py`, 2 runs) | 250 of 250 each; only Ashley's points differ |
| Same test on the original (control) | fails, as it should |
| Running game, table above | exactly half |
| All earlier features (`tests/run_proofs.sh 131`), disc check | correct; only intended files differ |

The shield half is proven by the code test only; no shield was carried in the running-game measurements.
Space: 10,032 bytes used, 6,048 left.
