# C2: Equipment Comparison (build 0.10)

_2026-12-22. Code: `psx/enh/compare.c`, menu calls redirected in `psx/edit_data.py`; setting `ENH_COMPARE`._

The original equip lists show the highlighted item's numbers and the total with it on, but not how it compares with the item worn.
Now, in ITEMS > EQUIP, when the highlighted item is not the one worn:
- **Class and affinity pages:** the difference with the worn item next to each bar (`+10`, `-6`, `±0`). This column is the game's own; the
  status screen uses it for temporary buffs.
- **EQP column** (RANGE, RISK, STR, INT, AGL): blue = better, orange = worse, white = same. For RISK, less is better.
Works for weapons, shields, armor (each arm on its own) and accessories. With nothing worn it compares with zero.

## Evidence
| Test | Result |
|---|---|
| In game, second items with chosen numbers: weapon, shield, right arm, body, accessory (`tests/scene_equipmenu*.lua`) | all differences and colors right by hand check |
| Highlighting the worn item | stock look |
| Putting a shield on from the list | works |
| All earlier features (`tests/run_proofs.sh`) and disc check | correct; only intended files differ |

## Limits
- The totals do not count that a two-handed weapon takes the shield off (as in the original).
- The type page (blunt, edged, piercing) shows no differences.
- Workshop and container screens are unchanged. Head and legs lists use the same code as the tested parts but were not opened.
Space: 7,072 bytes used, 9,008 left.
