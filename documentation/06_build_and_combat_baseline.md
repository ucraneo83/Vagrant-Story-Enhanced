# Build Baseline and Original Combat Formula

_2026-12-22. rood-reverse commit `b96d28fe525eecc2ed1329957ce5c0825cc3c23b`, in WSL at `~/vs/rood-reverse`._

## Build result: PASS
| Check | Result |
|---|---|
| Rebuilt disc vs. original | SHA1 `38c63db6c49a06b91d87cd5a4e31b1ec68fe212c`, 0 of 750,643,152 bytes differ |
| Program files hashed independently | 356 compared, 0 different |
| `INCLUDE_ASM` stubs in C | 0 (some hand-written `.s` files remain) |
| First build / disc image | 1m52s including downloads / 8 s |

Rebuild (in WSL):

    . ~/VagrantStoryEnhanced/tools/env.sh
    cd ~/vs/rood-reverse && make -j8 && make image

`binutils-mipsel` and `clang-format` are Ubuntu packages unpacked in `~/vs/sysroot` (no root install).
The repo fetched its own pinned compilers, mkpsxiso 2.30 and xdelta3 3.2.0.

## Source edits reach the disc
> **Corrected by later boot tests:** the edit that adds code links cleanly but CRASHES in the emulator. Do not grow existing battle code; add new code with `psx/tail_inject.py`.

- Same-size edit: exactly 1 byte changed, in BATTLE.PRG only.
- Edit that adds code (+44 bytes): links (but crashes when booted); menus, effects, INITBTL and SLUS are relinked to the new addresses.
- xdelta patch of that disc: 292 KB; applying it to the original reproduces the edited disc exactly.
- `make` exits with an error on any edited build, because its last step compares with the original. Enhanced builds need their own target.

BATTLE.PRG ends at `0x800F5924`; the next overlay loads at `0x800F9800`. That leaves 16,092 bytes,
all zero at run time in the scenes tested so far.

## Physical damage (`getPhysicalAttackDamage`, `src/BATTLE/BATTLE.PRG/146C.c`)
Integer math; divisions truncate. "Drawn" terms count only with the weapon drawn.

    W       = (weapon type + weapon affinity + weapon class
               - 100*(DP lost)/maxDP + PP*categoryBonus/maxPP      [drawn]
               + accessory type/class/affinity) / 4 + 100
    attack  = (STR + weapon STR + accessory STR) * W / 100
    attack  = attack * (action.statFactor*10 + 100) / 100
    defense = [ (target STR + accessory STR - 20) * (100 + limb type + limb affinity + accessory terms)
               + shield STR * shield factor                        [drawn]
               + armor STR  * armor factor ] / (100 + target RISK/2)
    damage  = max(0, attack - defense), after +/-5% gem effects
    then +1..5 random; halved if the attacker's right arm is down
    basic attacks (action id < 6): (attacker RISK/10 + 10)% chance of double damage

## Hit chance (`getAgilityDifference`; other actions use other functions)
    chance = attacker AGI*(100-RISK)/100 - (target AGI + limb bonus)*(100-RISK)/100 + 100
             + random -5..+5 + gem bonuses
Doubled if the target's left arm is down, capped at 100. The player gets a hidden +10.

## What this means for balance
1. **Tiny hits come from subtraction.** Once defense >= attack, damage is 0 and only the random +1..5 remains.
2. **Weapon-side affinity is weak**: divided by 4, so -40 costs 10% of attack.
3. **Target-side resistance is strong**: full weight on defense, so +40 adds 40% to that part of defense.
4. Attacker RISK does not lower physical damage. It lowers hit chance and raises the double-damage chance. Target RISK lowers its defense.

Illustrative numbers (`tools/damage_model.py`; made-up stats, not game data), before the random part:

| Case | Attack | Defense | Stock | Weapon penalty x0.7 (old A1) | Resistance x0.7 |
|---|---|---|---|---|---|
| Neutral | 132 | 100 | 32 | 32 | 32 |
| Bad weapon affinity | 107 | 100 | 7 | 15 | 7 |
| Resistant limb | 132 | 150 | 0 | 0 | 0 |
| Both | 107 | 150 | 0 | 0 | 0 |

Neither scaling rescues the last two cases. A soft floor does: when attack - defense falls below some share of
attack, ease toward a small minimum instead of 0. Intended immunities must be exempted.

## Not done yet
- Real stats and formula proof: see `08_combat_measurements.md`.
- Magic damage, chain timing, Break Arts and durability not yet written up.
