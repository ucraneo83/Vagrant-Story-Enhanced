# 47. A foe that dies flashed white for one picture

30 December 2026. Found while playing the optional rooms with pictures (24/9): a killed skeleton lay plain white on the floor, and in the next picture he was gone.

**On the PlayStation** (`tests/scene_ghost.lua` with `VS_KILL=1 VS_STRONG=1 VS_STEP=1`, every single picture): blue, then black, then fading away. Never white.

**In ours** (`tests/pc_deathfade.py`, which starts the game's own fade on a standing foe and films every 1/60 second; builds 18 and 19 so far): blue, black, **one picture white**, black, gone.

**Cause:** in one and the same step the game turns the foe's palette white and begins to draw him see-through and dark; together that gives a dark figure. The PC version shows more pictures than the game has steps. Such a picture in between draws
the people of the last step again, solid as they were then, but with the palettes as they are by now: a solid white figure for 1/60 second. For flat pictures rood-boi keeps which version of a palette they were drawn with; for people it did not
("they have no history", `gpu_hw.c`).

**Fix** (`pc/apply.py`, "a foe that dies flashed white"): people, foes and weapons remember their versions too and go back to them when drawn again. It holds for every sudden change of a palette, not only for deaths.

**Checked** (Windows, graphics): `tests/pc_deathfade.py`, 110 pictures one after another: build 18 white in one of them (the 50th), build 19 in none; looked at as well.
