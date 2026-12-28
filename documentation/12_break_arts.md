# A4: Break Arts, Measured, then Option C (build 0.4, at the end)

_2026-12-22. Stock game data; averages use build 0.3's 10% damage floor. Tools: `tests/survey_arts.py`, `tests/propose_arts.py`, `tests/scene_art.lua`._

## How they work
- 40 arts: 4 tiers for each of 10 weapon classes (bare hands included). HP cost by tier: 25, 40, 55, 75.
- Power on attack by tier: x1.1, x1.2, x1.2, x1.3. Bare hands: x1.2, x1.3, x1.3, x1.5.
- 9 arts strike twice; the second strike is a full x1.0 attack added to the same hit: Double Fang, Swallow Slash, Ignis Wheel,
  Hex Flux, all four crossbow arts, and Vermillion Aura (bare hands).
- Many arts force a damage type or affinity. That is their tactical use, but it can also make them weaker than a normal hit.
- Tier 2 often adds a status (paralysis, poison, numbness, curse, equipment down). Not valued in the numbers below.
- Hit chance rule is the same as a normal attack. They cost no RISK and get no double-damage roll.
- Price and power are data in SLUS_010.40, shared with three bosses.

## In the real game (stock disc, first Bat, starting sword)
| Art | HP paid | Damage | Model |
|---|---|---|---|
| Normal hit | 0 | 51-56 | 51-55 |
| Rending Gale | 25 | 62 | 58-62 |
| Vile Scar | 40 | 76 | 73-77 |
| Cherry Ronde | 55 | 60 | 57-61 |
| Papillon Reel | 75 | 82 | 82-86 |
| Vile Scar + Double Fang's second strike (test only) | 40 | 128 | 120-128 |

One use each.

## Against every placed enemy, same-zone weapons, best limb, STR 130
Average damage: normal hit 35; a 4-hit chain with two Heavy Shots about 86, for about 4 RISK.

| Tier | HP cost | Damage | Extra damage per HP paid |
|---|---|---|---|
| 1 | 25 | 42 | 0.28 |
| 2 | 40 | 51 | 0.41 |
| 3 | 55 | 62 | 0.50 |
| 4 | 75 | 67 | 0.43 |

- A short chain beats every tier on average and costs no HP.
- Only 2 of 9 weapon classes get stronger with every tier.
- Weakest: Shadoweave (dagger) and Sirocco (staff) do less than a normal hit on average.

## Options (average damage / extra damage per HP, STR 130)
| | Tier 1 | Tier 2 | Tier 3 | Tier 4 | Tiers in order |
|---|---|---|---|---|---|
| Stock | 25 HP: 42 / 0.28 | 40 HP: 51 / 0.41 | 55 HP: 62 / 0.50 | 75 HP: 67 / 0.43 | 2 of 9 |
| A: cheaper only | 15 HP: 42 / 0.47 | 25 HP: 51 / 0.66 | 35 HP: 62 / 0.79 | 45 HP: 67 / 0.72 | 2 of 9 |
| B: stronger only | 25 HP: 52 / 0.70 | 40 HP: 73 / 0.96 | 55 HP: 98 / 1.16 | 75 HP: 143 / 1.45 | 8 of 9 |
| C: both, milder | 20 HP: 52 / 0.84 | 30 HP: 61 / 0.89 | 40 HP: 85 / 1.25 | 55 HP: 116 / 1.48 | 7 of 9 |

Power, one-strike arts: B x1.2/1.4/1.6/1.9, C x1.2/1.3/1.5/1.7. First strike of two-strike arts: B x1.2/1.2/1.3/1.5, C x1.1/1.2/1.2/1.4.

Recommended: **C**. A leaves them pointless; B doubles the top tier and risks trivial bosses.

## Limits
- Bare hands not in the averages. Status effects, gems and Phantom Points not valued.
- Same caveats on Ashley's real STR as doc 08.

---

# Option C, as Built (build 0.4)

_2026-12-22. Chosen by the project owner. Code: `psx/enh/arts.c`, `floor.c`; data: `psx/edit_data.py`; values: `psx/enh/config.h`._

- Ashley's HP cost by tier: 20, 30, 40, 55. First-strike power as listed for option C.
- Bare hands (not measured): same prices; power x1.3, x1.4, x1.3, x1.9, keeping most of their stock lead. Tier 3 (two strikes) is only cheaper.
- **Enemies are unchanged.** Rosencrantz, Neesa and Tieger use the same action records, and the enemy AI reads the price directly.
  So the shared price and power stay stock. Ashley's prices sit in the unused last byte of each art's name; her payments and the
  Break Arts menu read that byte. Her extra power is added in the damage hook.
- No change to affinities, types, statuses, range or unlock points. Shadoweave and Sirocco are better but still weak.

| Test | Result |
|---|---|
| Prices: every art, HP around every limit, both sides, all 6 callers (`tests/test_arts.py`, 2 runs) | 8,160 of 8,160 each |
| Power: random stats, both strikes, Ashley and enemies (same, 2 runs) | 4,000 of 4,000 each |
| Earlier features on this build | floor 1,500, RISK 6,615, chain 20,992: all correct |

Real game, first Bat, starting sword, one use each:

| Art | Stock: HP / damage | 0.4: HP / damage |
|---|---|---|
| Rending Gale | 25 / 62 | 20 / 73 |
| Vile Scar | 40 / 76 | 30 / 87 |
| Cherry Ronde | 55 / 60 | 40 / 93 |
| Papillon Reel | 75 / 82 | 55 / 126 |

The menu shows the new prices and the targeting preview the new expected damage.
Space: 992 bytes used, 752 left before the load size in SLUS must change.
Not tested in game: other weapon classes, the three bosses, Break Arts after a memory card load.
