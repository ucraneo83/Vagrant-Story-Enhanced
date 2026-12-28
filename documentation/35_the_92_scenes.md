# 35. The 92 story scenes the port's list lacks, against the PlayStation (build 13)

27 December 2026: the remaining story scripts compared with the PlayStation, all 92, and corrected.

rood-boi's scene list does not hold every script the game can run. `tests/scenes_more.py` finds the others from the room and event files (92, `tests/scenes_more.json`: zone, room, event, the story flags).

## How they are compared

1. `tests/scene_more_ref.py` films each on the emulated PlayStation (the original disc), a picture every 30 frames.
2. `tests/scene_more_pc.py` films the same in our version (Handheld, 640 x 400). It starts the scene's event with a trigger of its own and waits for exactly that event; the button is pressed only while a script runs (else Ashley draws his weapon and the event never comes).
   The port's `snapshot rewind`, used to go back to the first room, stops the game in some rooms: such a scene is filmed once more in a new game. It is a developer's tool, nothing a player meets. Events the game chains to a change of room are started with `VS_FIRST=1`, instead of the room's own script, on both sides. An event after a won fight: the trigger on the PlayStation (`VS_LONG=1` gives a long scene before it the time), in ours `VS_AFTER=1`, asked for as the game asks and confirmed at once. The openings of rooms 5/0 and 5/1 are filmed as chains (`005-00-chain`, `005-01-chain`): their events 4, 5, 6, 8 and 15 stay black alone. So the list has 90 entries for the 92 scripts.
   A first round had counted some events as filmed that had not run; the log of each scene now says whether its event ran.
   `VS_SHADERS` tries shaders without a build, `VS_SET` settings, `VS_HOOK` runs a file at every picture.
3. `tests/scene_more_sheet.py` / `scene_more_all.py` lay both side by side, the least alike first. Every sheet was looked at.

## What was wrong

| Seen in | Fault | Cause | Correction |
|---|---|---|---|
| 022-06, 053-01, 063, 065, 006-00 | ice, bubbles, shock waves, breath pale | the base look adds effects as light adds up (two halves give 69 %); the PlayStation adds the colours | "Soft light effects" off unless chosen; then no storage above full white either |
| 005-00, 007-00, 017, 024-11, 060, 062, 048-03 | stained glass and lamps white, also in a red flash | "glowing" texels were never darkened | never brighter than the game draws them |
| 060, 061, 063 | the fade from white at the start cut off, only a shadow white | an echo of the last picture makes the whole picture count as flat (2D), which white fades leave out | while such an echo covers the screen the white is for all of it |
| 049-05 | a blade at the camera plain white | its place followed the PlayStation's limit (twice the size), its texture the true depth | corners nearer than the limit count as lying at it, texture too; also for rooms |
| 021-00 | a step through the tree beside Ashley | build 11 treated only polygons wholly at the lens | every corner by itself |
| 002-01 | the lightning's sheet ended before the left edge | the picture is wider than the PlayStation's | sheets over the whole screen are made wider |
| 022-06, 012-00 | black specks over ice and dust, dark rims | smoothed textures: an empty texel filled by its neighbours counted as solid | as see-through as those neighbours |
| 066-00 | a burning city glows yellow, not red | some 155 faint pictures over each other: the PlayStation has 32 steps a channel and drops the weak green and blue in each, we added every fraction | what its dither and cut take off a layer on average (4 of 248) is taken off here too |
| 056-14 | orange walls in a dark crypt | the lamps' own light, though the lanterns do not burn there | a lamp with nothing bright around it in the room's colours is out |
| Game Over (met by chance in 012-00) | for one frame the picture 26 pixels to the left, coloured noise at the right edge | the place of the new picture was taken from the area it was drawn in; a frame with nothing but 2D has the 4:3 middle as its area | the two buffers lie a whole picture apart |
| 050-17 | black smoke out of a body covers it | a sprite is tested at its nearest point (so that flames do not cut into walls), which lifts it out of the body; the PlayStation sorts it by its centre | darkening sprites over a character are tested by their centre |
| 019-00 events 26, 56, 82, run in the wrong room by the test | the game stopped ("attempt to use null value") | a script links a character who is not there; the PlayStation reads empty memory and goes on | all functions a script calls with a character's number leave a missing one alone |

## Left as it is

- 022-00, the red flash: green and blue agree, red is stronger in the reference. The emulator's software renderer lets a tinted copy pass full brightness before it is averaged; the PlayStation's chip caps it first, as we do (from what is documented about it; not measured on a console).
- 050-22 and others: a lamp's light on the wall beside it is stronger and warmer than there: our added light, wanted.
- The wide picture shows more at the sides; people and walls have our light and smooth textures: wanted.

## Checked

- Every scene of the list, side by side, and each event's log says it ran. The run over the whole list came before the last two changes (smoke behind bodies, missing characters); the events and both openings, 20 of them, were filmed with those too. Game Over frame by frame: the coloured strip shows with the build before, not with this one.
- The 15 tests of `tests/pc_all.sh` on the Steam Deck build.
- The change of the setting for older installations (`.glows_13` in `play.sh`): on, never written, chosen again after the update. The same lines of `play.bat`: the same three cases.
- Three earlier scenes (78 pictures) against build 11: at most 1.9 of 255 apart.
- Not checked: a real Steam Deck; the speed. Event 52 (room 50/17): the PlayStation's film was started without the boss, so the boss itself is not compared there.
