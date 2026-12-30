# 45. The signs in the balloon over a foe (for build 18)

30 December 2026. Found with the before and after pictures of 43: the balloon at the edge was right, but empty; so was one in the middle of the picture.

**On the PlayStation** (`tests/scene_balloon.lua`, the game's own balloon and each kind): a foe who has noticed Ashley gets a round balloon with one, two, then three dots,
and just before he acts a jagged one with "!". It tells the player when an attack comes.

**What a player saw** in our PC version (build 17, `tests/pc_balloon.py`; the cause is in the rood-boi version all our builds use, so the earlier ones have it too): the balloons, but without dots and "!", whenever the
balloon moved between two game frames, which is nearly always, as foes move. It was in the pictures of the story too: I took the empty balloons for right (41 says "a white
dash is a speech bubble opening") without comparing them. That was a mistake.

**Cause, in rood-boi.** To move smoothly at the display's rate, a balloon is redrawn as an element of its own from the pieces the game listed. The game puts each piece at the
head of its slot, so the last one, the balloon, is drawn first and the signs on top, with the texture page the balloon set. The element took the pieces in the order of the list:
the signs first and without a page, then the balloon over them. (rood-boi's own plugin draws balloons in the right order; it was not the one drawing here.)

**Correction** (`pc/apply.py`, `hud_bridge.c`): the pieces of a balloon the game drew itself are taken last to first and start with the balloon's page. Display only.

**Tested**: `tests/pc_balloon.py` on Windows with graphics: build 17 empty, build 18 one, two, three dots and "!" as on the PlayStation. Kinds 5 to 7 (heart, surprise strokes, "?") could not be shown by the
test, the foe was attacking by then; the surprise strokes and "?" have no sign inside a balloon.
