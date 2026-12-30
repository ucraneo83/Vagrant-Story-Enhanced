# 43. Wide screen: numbers, words, arrow and rain at the sides (for build 18)

30 December 2026. Found by looking through the pictures of the story on Windows (41, w4: 0163 and 0325): the orange arrow that points to a foe out of
sight stood inside the picture, beside a foe in plain sight.

**Cause.** The original asks whether something lies on the screen by its own 320 dots. rood-boi shows more at the sides in wide screen (at 16:10 from -32 to 352),
but some places of the battle display still asked for 0 to 320:

| Place | What a player saw in wide screen, near the left or right edge |
|---|---|
| `vs_battle_drawActorMarker` | the arrow stands 32 dots inside the picture; it appears although the foe can be seen |
| `vs_battle_queueActorValueLabel`, `vs_battle_drawActorValueLabel` | no damage number over a foe there |
| `vs_battle_queueActorStatusLabel`, `vs_battle_drawActorStatusLabel` | no status word there |
| `vs_battle_drawLockedFloatingLabel` | no LOCKED label there |
| `vs_battle_updateAndDrawFloatingLabels`, `vs_battle_placeActorValueLabel` | numbers and words held 32 dots inside the 4:3 picture: beside the foe instead of over him |
| `vs_effects_drawRainParticles` | no rain there |

**Correction** (`pc/apply.py`): they ask `psx.worldViewSpan()`, the edges the picture really has, as rood-boi's snow and embers already do. At 4:3 the edges
are 0 and 320 and nothing changes. Display only: no rule of the battle is touched.

**Tested** (30 December 2026): `tests/pc_wide.py` turns the camera round a foe on real floor and reads what the game decided: at 16:9 build 17 calls him out of sight from x 300 on
and puts the arrow at 304; build 18 sees him up to 358, the edge less 16 dots, and puts the arrow there; at 4:3 both are the same. It is one of the 20 tests of `pc_all.sh`.
`tests/pc_widepics.py` (Windows, graphics): with the foe at x 335 build 18 shows balloon, number and word beside him, build 17 no balloon and the texts further in.
`tests/pc_rain.py`: of the same drops build 17 draws 1,801 at 4:3 and 1,891 at 16:9, build 18 1,767 and 2,402. Not seen in a picture: the rain at the sides, and LOCKED at the edge.
