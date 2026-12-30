# 41. Both playthroughs on build 17 (God mode on)

29 December 2026. Rule for these runs: God mode on,
played mechanically, and the pictures looked at for mistakes. Damage and death are checked apart with God mode off (40_god_mode.md).

## 1. The story in one run (Linux program of the Steam Deck build, no picture, no sound)
`python3 tests/play_story.py one - 5300`: **New Game to the credits and the title screen in one unbroken run, 30 minutes**, no save state loaded.
- Every goal of the route reached, 189 rooms seen (186 of the 364 rooms of the map, two of the prologue and the last fight's), 16 of 16 running jumps made.
- No crash, no missing function, nothing refused in the game's log; God mode never went off by itself.
- The wrong lift in the last cathedral (37_whole_game_playthrough.md) is no longer taken.

The script had 63 helps (HELP in its log): God mode and raised values (2), set down past an obstacle or at a place it could not reach (54), a key or
sigil given for a door instead of fetched (7: 459, 460, 466, 469, 474, 477, 478). So this run does not show that every jump can be made, or how hard the game is.

**What this run left out (found afterwards):** `tests/play_drops.py` reads from the disc where every key comes from. The seven given ones are 459 (chest
in 49/8), 460 (chest in 30/3), 469 (chest in 48/7), 466 (foe in 12/0), 474 (foe in 49/5), 477 (foe in 24/4) and 478 (foe in 24/15). A player has to win those
fights. The run did win the one in 24/15; those in 49/5 and 24/1 (key 476, for 24/4) followed in part 2, with the chests in 49/8 and 48/7. Not played
in this run: the fights in 12/0 and 24/4, and the chest in 30/3.
The script now goes for each key where the game gives it.

**Second story run, with the keys** (29 December, evening): New Game to the credits and the title screen again, this time in three stretches joined by save
states at step 75 (time was up once, one of the script's own limits once). It won the boss fight in 12/0 (277 HP) and those in 49/5, 24/1 and 24/4 (789 HP)
and fetched keys 466, 469, 474, 476 and 477 itself. Still given: 459 (on the way chosen its chest lay behind the door it opens), 460 (its chest belongs to a later
part of the story) and 478 (the way to the foe in 24/15 leads over a lift in 24/13 three blocks above the highest ledge: a crate has to be stacked).
No crash, no missing function, no hang.

## 2. The optional rooms (same program, no picture)
`play_story.py NAME STATE SECONDS explore`, from a save state of the story run taken before the last cathedral; four starts, 47 minutes in all.
**331 of the 364 rooms of the map were then played**, 145 of them in this part: 190 fights won, 42 chests opened. No crash, no missing function,
no hang. The script was set past obstacles 110 times and its full bag was emptied of ordinary items 5 times. One key was given; key 461, which
opens several doors, it fetched from its chest itself.

What looked like a fault and was not:
- Room 48/21: every way out ended at the door he came from. There is a pit across the room and the script walked into it. The game puts him back
  at the door, as it should; with God mode on he lost no HP, 20 falls in all.
- Room 55/7: the scene after the fight never went on. His bag was full (64 of 64), the foe had dropped a key, and the game does not let a key be
  left behind. The script had wandered into the inventory behind the list; Cross twice brings the list back. The player has to throw something away.
- From inside the last cathedral there is no way back to the other areas. That is the story.

The 33 rooms not played:
| Rooms | Why |
|---|---|
| 41/0, 41/1, 41/2 | the door in 28/8 opens only when the game has been finished once (flag 2, normalModeCleared): second playthrough |
| 55/18 and all 26 rooms of area 56 | behind the door in 55/17 with key 462, which a foe in 41/2 drops: second playthrough too |
| 24/4 | door in 24/5 with key 476 from a foe in 24/1; played in the second story run |
| 12/0 | the boss room before area 28; afterwards the same door leads to 12/1, which was played; 12/0 itself was played in the second story run |
| 15/7 | the earlier version of 15/8, which was played |

So 30 of the 33 need a finished game, and with the second story run **333 of 364 rooms** are played.

Seven chests did not open for the script, and none of them is a fault (`tests/play_chests.py`, read from the disc): 9/5, 13/0, 15/6, 44/0 and 47/0 are
storage containers, which open their own menu and never count as opened; 37/0 and 53/15 are sealed by magic and need the spell Unlock. The game has 53
treasure chests and 11 containers.

## 3. Pictures (Windows program, GTX 1650, Handheld look, no window)
`LOOK=handheld PICS=600 play_story.py NAME ...` keeps the picture as shown every 600 steps (10 s of play); `tests/play_sheets.py` puts them on sheets.
The game runs without a window and without sound; save states made and loaded on Windows work.

| Piece | From - to | Pictures | Found |
|---|---|---|---|
| w1 | New Game - 9/7 | 115 | nothing wrong |
| w2 | 9/7 - 9/17, the boss of 12/0 | 100 looked at (the rest: a practice dummy) | nothing wrong |
| w3 | 9/17 - 15/1, story step 21 | 119 | nothing wrong |
| w4 | 15/1 - 28/11, story step 55 | 440 | **one fault: the arrow to a foe out of sight stands inside the wide picture** (43_wide_screen_labels.md) |
| w5 | 28/11 - 49/2, story step 58 | 148 (100 of them different: then the script stood in a reward list) | nothing wrong in the picture; one thing to test: a save state made while the Organize menu is open shows a black picture when loaded in a new game |
| w6 | 49/2 - 48/22, story step 58, keys 459 and 469 fetched | 163 | nothing wrong |
| w7 | 48/22 - 30/4, story step 74, 47 rooms | 354 | nothing wrong (three odd things compared, below); key 460 given |
| w8 | 30/4 - 23/1, story step 75, 22 rooms, the bosses of 31/0, 22/4, 22/0, 22/6, 24/0 and 24/11 | 114 | nothing wrong |
| w9, w10 | 23/1 - 24/13, story step 75, the fights in 24/1 and 24/4, keys 476 and 477 fetched | 42 | nothing wrong |
| w11 | 24/13 - the staff roll: the boss of 24/15 (key 478 won there), 25/1, both last fights, the ending | 201 | **one fault: the tower is missing in the last boss's special attack** (46) |

Looked odd and is right: a black torch holder in 5/0 and 7/0 (as black on the PlayStation: refm2/005-00-chain, picture 6240); a white dash is a speech bubble
opening (**corrected 30 December: the balloons over foes were not right, their dots and "!" were missing: 45**); foes bright red for a moment (the original's `vs_effects_tintActionActorRed`, when a foe starts an action); a barred window seen from its side in 17/0.

Compared with the PlayStation (`tests/spots_pc.py`, `tests/scene_spots.lua`, `tests/spots_sheet.py`: Ashley on the same spots, seen from the same four sides,
in both):
- 13/15 and 13/13, a black block hides Ashley (w3, 0082 and 0084). The room has a high walkway with a black outer side; beside it, seen from the far side, the
  PlayStation hides him behind the same black in the same way. No fault.
- 50/5 and 50/9, black beams and an almost black picture; 40/0, leaves over Ashley and black tops of the trunks (w4): the same on the PlayStation, from 35 spots.
  No fault. The arrow to a foe out of sight stands at the picture's edge there, in ours inside it: the fault in 43_wide_screen_labels.md.
- 15/10, Ashley glaringly bright (w4, 0042): the daylight as the gate opens, the same on the PlayStation. 29/0, a black box beside the fight (w4, 0387): the underside
  of the canopy, the same from 9 spots. No fault.
- 50/17, black smoke from a burning body: compared with the PlayStation on 27 December in the scene of the same room (35_the_92_scenes.md). In the fight itself it
  was not compared: the boss did not appear in the emulator with the flags set by hand.
- 51/6, the line "..re you alive? Agent Riot?" (w5, 0043) stands like that in the game's own text (event 77): a voice half heard.
- 48/21, a darker square with straight edges around Ashley in the glow of the magic circle (w7, 0146; also 22/7 and 24/3): the wall of the doorway, drawn half
  see-through. The PlayStation draws the same square before the same circle. No fault.
- 53/13, a ghost plain grey for a moment (w7, 0201), and a foe plain white in 49/10: foes that appear out of nowhere come in white, turn grey and then take their colours. The
  PlayStation shows the same in 49/10 (`tests/scene_warp.lua`, frames 683 to 715). A dying ghost turns deep blue, then black, in both. No fault.
- 49/10, 53/4 and others, Ashley in a doorway hidden behind a black block (w7, 0041, 0079): compared in 53/2, which has no foes, from 6 spots beside its doorways and four
  straight sides (`DOORS=1 YAWS=0,1024,2048,3072 spots_pc.py`): the PlayStation hides him behind the same black block from the same sides. No fault.
- "MISS" half high (w7, 0225): the label as it pops up, not hidden by the beam.
- 27/0 and 70/0, speech bubbles without letters (w11, 0085, 0107): they open empty and the letters follow, on the PlayStation too.
- 66/0, black specks at the left edge as the sunrise fades in (w11, 0158): dark places of the painting that comes in, the same picture by picture on the PlayStation. In our wide
  picture the painting fills the screen, so a strip of it is cut off above and below: the feet and the shadow of the two figures are not seen. Left as it is.
- 27/1, the hard-edged white beam of the last boss (w11, 0127, 0137): the same on the PlayStation. The tower in front of it is not: 46.

w11 ended in the staff roll, at a time limit of the script (600 s, too short with the picture on; now 2400), not at the title screen; both runs without picture reached it on this build.

## Optional rooms with pictures (30 December, Windows, build 18; first part)

`play_story.py r1/r2/r3 STATE SECONDS explore` with `LOOK=handheld PICS=600`; the story flags of step 75 were taken from the end of w10 (build 17) into a new game of build 18, since save states belong to one build. 208 rooms had been seen in the
story's pictures; after this part about 233 of 364. Three helps are new, all written in the log: foes begin with 40 HP (one was immune to the first sword and held the run up for ten minutes), and where the script does not find the way
through a door that is open to a player he is set down behind it (24/2, a lift). Looked at: 334 pictures.

| seen | on the PlayStation | verdict |
|---|---|---|
| 28/15, a foe plain bright red | the same while he comes out (`scene_ghost.lua`, frames 598, 748) | right |
| 52/0 to 52/7, rooms nearly black | as dark or darker | right |
| 48/21, 48/12, grey scribble in the flame of "Degenerate" | Ashley's body flashes white and keeps its dark dots (frame 983) | right |
| 32/3, "STR-up" crossed out | the game's own sign: the effect is over | right |
| 24/9, a killed skeleton plain **white** for one picture | blue, then black, never white (every single picture filmed) | **a fault**, fixed for build 19: 47 |
| 48/12 and 32/7, a black pillar in front | 32/7: the same black block with the same edge, half over Ashley; 48/12 is of the same kind | right |
| 52/2, floor flat grey for a moment under "Lightning Bolt" | not filmed yet | to compare |

**Second part** (30 December, the first program of build 19, areas 55, 28, 32, 35, 37 and 51): 281 of 364 rooms seen, 216 more pictures looked at, no new fault. About 50 rooms can still be reached (40, 48, 49, 50, 53, 54 and a few single ones); the other 30 need a
finished game. In 51 the game's own countdown ran out once and set Ashley back to its start, as it should. 55/4, a wall over Ashley at a doorway: compared from 4 spots and four sides, the same on the PlayStation.

**Edges and camera movement in every shape** (`tests/pc_edges.py`, rooms 32/3 and 48/13, the camera turning, every picture of the same game moment as 4:3, 16:10 and 16:9): the narrower picture is the middle of the wider one, no empty strips, even
steps. Looked at as well.
