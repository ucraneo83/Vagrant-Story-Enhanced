# A2: Slower RISK Build-up (build 0.2)

_2026-12-22. Code: `psx/enh/risk.c`; setting `ENH_RISK_CUT 20` in `psx/enh/config.h`._

## How RISK works in the original (from the code)
- It rises when an action whose price is RISK is paid (`getActionCost`, one paying call at `0x800862E4`).
  Base price: the weapon's own cost for a normal swing (1 for the starting weapon); chain and defense abilities cost 1-6.
- One status also adds RISK by itself, 1 per half second or so in one camera mode. Not changed.
- From the 10th hit, chain abilities add hits*hits/10 on top. This is the brake on endless chains.
- It never blocks an action: past 100 it just stays at 100.
- Recovery timers: about 1 point per 2 s with the weapon drawn, 4 times faster with it put away. Not changed.
- Effects: lowers your hit chance and your dodge, lowers your defense (half strength), raises double-damage chance (+1% per 10).

## Rule
Ashley's base prices cost 20% less. Fractions are carried over, because 20% of 1 would round to nothing: five 1-point
hits cost 4. The long-chain surcharge, enemies, MP, HP and PP prices are not changed.

## Evidence
| Test | Result |
|---|---|
| Game's own code, random action sequences (`tests/test_risk.py`) | 9,836 of 9,836 correct; base RISK 20.0% lower |
| Damage floor on the same build | 1,500 of 1,500 correct |
| Real 16-hit chain, both discs, scripted timing (`tests/scene_chain.lua`) | below |

| Hit | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Stock | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 20 | 33 | 48 | 65 | 85 | 100 |
| 0.2 | 1 | 2 | 3 | 4 | 4 | 5 | 6 | 7 | 8 | 18 | 31 | 46 | 63 | 83 | 100 |

Harness: Heavy Shot and Mind Assault unlocked and mapped, HP pinned. The rest is the game.

## Notes
- The effect is mild with cheap weapons and abilities, larger with prices of 3-6.
- Menus still show the original prices.
- Chain timing: see `11_chain_window.md`.
- Not played: normal progress, defense abilities, bosses.
