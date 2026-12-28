# C1: Quick Weapon Switch - Design, then as Built (0.7, at the end)

_2026-12-22. Approved the same day._

## Today, in the original
TRIANGLE > ITEMS > EQUIP > WEAPON slot > pick > back out. By script, pauses included: 7 presses and about 7 s to the swap, then 3 more presses and 3-4 s to leave. A practiced player is faster.
The game allows this in battle too, whenever Ashley is idle. It costs nothing, so a faster way adds no new power, only comfort.
(Timed with a second weapon placed in the save by the harness; the stock swap itself works fine with it.)

## Proposal
**Hold L2** (the existing shortcut ring) and tap **R1 / L1** to go through the carried weapons. **Release L2** to equip the one shown.
- L1 and R1 do nothing in the ring today; every other direction and face button is taken.
- The ring already opens only when Ashley is idle and ready, and it freezes the action. The switch inherits those limits.
- The info box shows the choice: name, class, type and affinity in the game's own codes, e.g. `Dandango  PRC/PHY`. With the weak-hit
  hint this is the fix for `RESISTS EGD`.
- Nothing loads until L2 is released, so passing over weapons is instant. Releasing on the current weapon, or pressing CROSS, changes nothing.

## Rules
| Case | Behavior |
|---|---|
| Which weapons | all assembled weapons carried (the game's limit is 8), in inventory order; no setup needed |
| Only one weapon | R1/L1 do nothing |
| Two-handed weapon with a shield on | shield comes off, as in the menu; it goes back on with the next one-handed weapon |
| Temporary weapon buffs (Fusion spells) | end, as in the menu |
| Wear and Phantom Points | saved to the old weapon first, as the menu does when it opens |
| Weapon drawn | stays drawn; new animations and model load from disc first (under a second in the emulator) |

## How the swap works (all pieces exist in the battle program or are small)
1. `vs_battle_copyUiWeaponStats` (and shield): write wear and PP back to the inventory.
2. Clear the equipped marks, set the new one, `vs_battle_equipWeapon`: stats, range, weapon class.
3. Free the old model and animations; queue the new class's animation set (data type 7) and the model (type 3); run the disc queue.
4. Refresh the actor. This step sits in the menu program today (`func_800FA2CC`, about 40 lines) and has to be rebuilt.

## Risks, and how each is checked
| Risk | Check |
|---|---|
| Memory leak or crash after many swaps | hundreds of swaps in a row, heap compared before and after, across all 10 weapon classes |
| Lost or duplicated wear, PP, gems | inventory compared byte by byte with the same swap done through the menu |
| Wrong animation or model | screenshots against the menu's result for each class |
| Slow disc on real hardware | cannot be tested here |
| Swap during a scene, a trap, a door | the ring is blocked there today; try it anyway |

Estimated size: 1.5-2.5 KB of the 13.2 KB left. Its own setting turns it off completely.

## Alternatives considered
- **B: three fixed presets**, as in the original plan. Needs a setup screen and space in the save file (there are 544 unused bytes).
  More work, more risk to saves; for 2-4 carried weapons it is no faster.
- **C: shortcut that only opens the weapon list** (about 3 presses instead of 7). Smallest risk, uses only stock code, but still several seconds.

Recommended: the ring version. If step 4 proves fragile in testing, C is the fallback and shares its first part.

---

# As Built (0.7)

_2026-12-22. Code: `psx/enh/switch.c`; setting `ENH_SWITCH`._

Built as designed, with these details:
- The picture holds for the load (15-55 frames in the emulator), so a half-changed Ashley is never drawn.
- CROSS does not cancel: in the ring it is the stock shortcut for a magic menu. Any shortcut button drops the choice. To cancel, go back
  round to the current weapon, or open any shortcut.
- The box shows name, type/affinity (gems included) and place, e.g. `Fandango`, `EGD/PHY   1/2`.
- Choosing is refused with the "invalid" sound when the game locks items (carrying a cube, hanging) or there is no other weapon.
- The shield memory is not saved: after loading a game, a shield taken off earlier must be put on by hand.

## Evidence
| Test | Result |
|---|---|
| Same swap by ring and by menu, all 9 weapon classes (`tests/cmp_all.sh`) | stats, inventory (wear, PP included) and actor data identical; only idle-pose frame, play clock and a texture slot differ |
| Repeated swaps between 8 weapons, sheathed, drawn, with an enemy attacking (`tests/scene_stress.lua`) | 182 done, 0 wrong, free memory identical before and after |
| Same with a shield | 70 without one worn, then 60 with: off for two-handed, back on for one-handed, 0 wrong |
| Five large later rooms | 95 done, 0 wrong; one room was in a story scene and refused all tries |
| Attack right after the swap, every class | all land |
| Moments when Ashley is being hit | refused, nothing changed |
| All earlier features (`tests/run_proofs.sh`) | all correct |

In two rooms the free memory at the end was slightly higher than at the start (rooms free things on their own); it never shrank.

## Memory card saves (`tests/scene_card.lua`)
A save made on the original disc with marked stats loads on 0.7 and gives the same result as on the original disc.
The harness only bypassed the "is this a save room" check. Not tested: saves with much progress, saving on 0.7 and loading on the original.

Not tested: switching from bare hands, real hardware, other emulators.
