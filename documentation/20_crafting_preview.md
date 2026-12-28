# C3: Crafting Preview (build 0.11)

_2026-12-22. Code: `psx/enh/craft.c` (and `compare.c`), menu calls redirected in `psx/edit_data.py`; setting `ENH_CRAFT`._

**What the original does:** COMBINE shows the full result, but only after both items are picked. In the list for the second item you see only
that item's own numbers, so searching for a good pair means picking, backing out and trying again.

**What 0.11 does:** once one item is chosen, the list for the other place shows what each candidate would *make*:
- the numbers of the result, with the difference to the item already chosen (blue better, orange worse, RISK: less is better);
- `Result: <name>` with material and type in the information box (needs the game's information setting on, as all descriptions do).
- **Hold L1** for the candidate's own numbers and description.
The final preview shows the same differences, against the item in the first place. Works for blades, shields and armor. Items this workshop cannot
work keep the original display and warning. The combining rules themselves are untouched: the result comes from the game's own functions.

## Evidence
| Test | Result |
|---|---|
| Blades, shields, armor, each filled in both orders (`tests/scene_craft.lua`) | list = final preview = item really made, 6 of 6; L1 6 of 6 |
| The same test on 0.10 | fails, as it should |
| Leaving without combining, then the assemble list and command menu (`scene_craftleak.lua`) | no marks left over |
| Equip lists of 0.10, weapon switch, all proofs (`run_proofs.sh 111`), disc check | correct; only intended files differ |

## Fault found and fixed before release
The first build crashed when moving through the list: `vs_battle_stringBuf` is a pointer to the text buffer, but was declared as the buffer, so the
menu's own state was overwritten. All other variables declared in `psx/enh` were compared with the game's headers: no other case.

## Limits
- One pair of items per type and order was combined to the end; the workshop was simulated by setting the room's workshop flag for all metals.
- Assembling (blade + grip) and gems are unchanged.
- The weapon ring (0.7) does not open while Ashley is being hit; this is the game's own rule (`scene_switchdrawn.lua`: 16 switched, 8 ring closed, 0 missed).
Space: 9,440 bytes used, 6,640 left.
