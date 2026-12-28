# PC Version: Battle Changes (step 2)

_2026-12-23. Base: rood-boi 22e901e. Our part is in `pc/`: `enhanced.zig` (rules), `enhanced.c` (settings and numbers), `apply.py` (puts both into a clean
checkout; stops if a place no longer matches). Build and install into the play folder: `tools/pc/build.sh` in WSL._

## Settings
Options > **Enhanced balance**. All on by default; off means the original rule. Same rules and numbers as the PSX patch 0.14, Ashley only.

| Option | Key in `settings.cfg` | PSX change |
|---|---|---|
| Minimum damage | `enh_damage_floor` | hits do at least 10% of attack power (doc 09) |
| Minimum spell hit | `enh_spell_floor` | the same for attack spells (doc 17) |
| Slower RISK | `enh_risk` | 20% less (doc 10) |
| Wider chains | `enh_chain` | wider button window (doc 11) |
| Better Break Arts | `enh_break_arts` | 20/30/40/55 HP, stronger (doc 12); both menus show the new price |
| Slower wear | `enh_wear` | weapon wears 25% less (doc 13) |
| Slower PP loss | `enh_pp_drain` | Phantom Points drain half as fast (doc 23) |

Break Art price and power share one switch here; the PSX patch has them as separate numbers.

## Checked
| Check | Result |
|---|---|
| Same battle data through the PSX programs' machine code and the PC functions (`pc_cases.py`, `pc_equal.py`): 10,800 hits, 4,320 spells, 9,000 action costs (HP, MP, RISK, PP), 5,400 wear cases | off = original PSX, on = PSX 0.14: 59,040 results, 0 different |
| Chain presses with real button input in a real fight, Normal mode, first link (`pc_chain.py`) | 14 presses as expected; 10 ticks after the hit: rejected with the option off, accepted with it on |
| Phantom Points, weapon drawn, 5,400 ticks (`pc_rules.py pp`) | 30 lost with the option off, 15 with it on |
| Options page and Break Art price in the original-style menus (`pc_menus.py`) | seven switches, act at once, no label cut; Rending Gale shows 20 HP |
| Settings file | switched-off options are saved and loaded |
| rood-boi's own checks of settings and option pages (`pc_probes.sh`) | pass; the expected number of pages was raised by one for our page |

## Not checked
- The modern-style menus' Break Art price (same function, not looked at).
- Later chain links and Easy mode by button press: the table is the PSX one, only the first Normal link was pressed.
- Play by a person: feel, sound, long sessions, saving in the PC version.
- Enemies' use of shared Break Arts in a real boss fight (their prices and power came out unchanged in the comparison).

## Limits
- The fractions saved for RISK, wear and Phantom Points (less than one point each) are not part of a save.
- **Do not share the program:** rood-boi forbids publishing its build folder, and the program contains text built from the disc. Testers need their own build.
- With graphics on and a busy computer a start can take two minutes; the no-graphics mode used by most tests takes five seconds.
