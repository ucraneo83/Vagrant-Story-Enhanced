# Right-Stick Camera and the Freeze Report (build 0.14)

_2026-12-23._

## Right-stick camera 
**Original:** any firm push of the right stick is turned into an R3 press, and R3 opens and closes the first-person view like Start.
**0.14** (`psx/enh/camera.c`, `ENH_CAMERA*`; pad code changed in `psx/edit_data.py`): the stick no longer counts as R3. It turns the game's follow
camera smoothly (right = view turns right) and tilts it (up = look up) within the range the game itself uses (-0x300 to -0x80). In the first-person
view it looks around, not inverted. Start and clicking R3 still open first person; L1/R1 still turn to the next 45 degree line, also from in between.
The left stick and D-pad in first person are as in the original (there up looks down). Needs an analog controller.
Tested in the emulator with a simulated analog pad (`tests/scene_camera.lua`): directions, dead zone, limits, many turns, L1/R1, Start, R3, Cross, walking.
**Confirmed in play on DuckStation (2026-12-23).** The PC version should copy these directions, speed and tilt range.

## Freeze report, 0.13, DuckStation (phone)
Targeting sphere on a soldier's legs, room 9/5, in the fight after the Guildenstern scene.
**NOT reproduced, cause NOT confirmed.** In PCSX-Redux, on the exact 0.13 disc, brought to the same fight through the real scene
(`scene_soak.lua`, `scene_aim.lua`): every button, right stick, all limbs, all hint texts, about 60,000 frames: no freeze, no stuck menu.
| Ruled out | How |
|---|---|
| Cutscene overwrites our code | all 16 KB compared after the scene: identical |
| Processor timing traps (load delay, HI/LO, delay slots) | `tests/hazards.py`: 0 in all added code |
| Weapon hint running out of its text | all hint kinds forced; 1,000 cases in `test_hint.py` |

**Suspect, changed in 0.14:** our variables shared 4 KB pages with our code, and the hint writes some every frame while the sphere is open.
DuckStation translates code by page and drops a page's translation on every write to it; the original has no such mix there. Now variables sit in
0x800F5930-0x800F5FFF (a page holding only variables) and code in 0x800F6000-0x800F87DF. No fixed-address store hits our code pages (101 checked).
Other possible cause: a DuckStation save state / "resume" from an older version (old program in memory with a new disc).
**Update 2026-12-23:** play went on with 0.14 in DuckStation, past that fight, without a freeze. That fits the suspect but does not prove it.

Proofs (`run_proofs.sh 141`), disc check, the fight on the new layout: all correct. Space: 4,128 bytes left for code, 1,168 for variables.

## Error found in the enemy surveys
In room files the enemy type is byte 4 of a placement, not byte 1 (its running number), which `tests/survey.py` used. Room 9/5 proves it (types 6 and 7,
HP 150 and 165). Enemy stats in the documents are right; **how often each enemy appears is not**, so averages weighted by placement (docs 08-13, 17) need redoing.
