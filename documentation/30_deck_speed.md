# Speed on the Steam Deck (builds 6 and 7, 2026-12-25)

On a real Deck the lighting ran well at first, then slowed down even on low settings; only the original look runs well.

## Did the program get slower? No, the picture got larger

Build 1 (the program of the first evening) and build 5, same settings, window 1280x800, GTX 1650 at full clock (`tests/pc_gpusteps.py`):

| | Graphics card, ms a picture | Processor, ms per 1/60 s |
|---|---|---|
| Build 1 | 6.0 | 15.0 to 16.5 |
| Build 5 | 6.1 to 6.5 | 14.6 to 16.6 |
| Build 1 at 960x720, as it ran on the Deck then (a 4:3 picture with bars) | 5.2 | 14 to 17 |

Builds since 2 fill the Deck's screen: 1.5 times the pixels, and the light was worked out for every one of them. The computer was busy with other work, so the processor's numbers are high and only good
for comparing. A smooth picture leaves 16.7 ms; the Deck's graphics and processor are slower than this computer's, and Handheld never had much room.

## Changes

- **Faster light** (Enhanced help; on at Low and Handheld): the light is worked out at 1.25 times the 3D picture's lines (600 instead of 800 on the Deck, 600 instead of 1080 or 2160 on a television) and
  enlarged. Text and menus stay sharp. Side by side the pictures are hard to tell apart.
- **Low**, a new quality below Handheld: the same without the smooth motion between the game's own pictures. The in-between pictures cost a quarter of the processor's work.
- Settings of older builds with Handheld on get the faster light once (`play.sh`).

| Full clock, room 9/3 | Light | Whole picture | Processor |
|---|---|---|---|
| 1920x1080, as build 5 | 5.4 ms | 9.0 ms | 15.9 ms |
| 1920x1080, Handheld of build 6 | 1.8 ms | 5.1 ms | 15.5 ms |
| 1920x1080, Low | 2.0 ms | 4.5 ms | 12.0 ms |

At 1280x800 the light works on the same 600 lines, so the cost is about that of build 1 at 960x720.

## A real Deck with build 6

First "slow, not 60": the resolution had been raised to 3x (2.25 times the pixels of 2x), and the lighting list (Low, Medium, High, Ultra, Original) taken for the quality. With Look remastered and Quality
handheld it "runs fine". Changing the lighting or the resolution alone does not bring back the smooth motion that the Original look turns off.

## Build 7: kept pictures copied only where they changed

For the smooth motion the base keeps every game picture whole (six images of 1024 x 512 times the resolution squared) and copies it back whole for each picture in between. The game draws into a small part of
them. Now every write to the live and the replay target is noted at the Vulkan calls (tiles of 32 x 32 PlayStation pixels), and only the tiles that differ are copied. Setting `enh_small_copy 0`: as before.

| GTX 1650 at full clock, 1280x800, room 9/3, two runs each | Whole copies | Changed tiles |
|---|---|---|
| Handheld (2x), a picture | 4.8 ms | 4.3 ms |
| of it the copies | 0.5 ms | 0.2 ms |
| Handheld at 3x, a picture | 8.2 ms | 7.0 ms |
| of it the copies | 1.2 ms | 0.4 ms |

The processor's time shows no clear difference.

`tests/pc_copycheck.py` (ROOD_COPY_CHECK=n) reads both sides back after every n-th copy and compares all six images: 1,450 copies in nine scenes, 0 images wrong. With the notes for drawing switched off on
purpose (-n) it reports 166 wrong images in 150 copies.

## More from the Deck (25 December, build 6), changed in build 7

| Seen | Cause | Change |
|---|---|---|
| The two guards seen from behind (room 9/8): striped blur, slow | The original's blur of people at the lens (SCREFF2): 315 tiles in three shifted copies, each with a capture of its own and a change of blending; 214 passes and 692 barriers a picture. Above the PlayStation's resolution the copies stand apart as stripes | the same three layers whole, sampled over a disc: 31 passes, 57 barriers, 6.5 to 4.7 ms a picture. At 1x as before |
| Opening the menu stops for half a second the first time | About 150 MB of picture memory made at that moment; the list of all rooms read from some 2000 places of the disc (0.3 to 0.4 s) | both at the start |
| (found with it) | the disc read 2 KB at a time, each with its own seek | as much as is asked for, up to 64 sectors at once |
| "Is the slot in use or free?" | a used slot holds a random number; read with a sign, about every second one was below zero: "In use", without place, HP, time | read without the sign; free slots say so |
| "Corrupted file" under This journey | entry 0 of the save points' names, away from one | the room Ashley is in |
| YES / NO of the container only by button | drawn side by side, but the question takes up and down | left and right too, in the modern menus |
| The graphs: where is the middle, gain or loss? | no mark at zero, the change only as a thin mark | zero in the middle with a line, gain green, loss red, new value and difference |

Critical hits "cause slowdown": not reproduced. `tests/pc_critical.py` strikes with RISK 1000 (always critical): 136 barriers and 77 passes at the blow, a normal hit 132 and 75; no memory or pipelines made in the fight.
Walls missing: the original's cutaway ("Classic"), by the camera's direction. System > Gameplay > Walls has others.

## Not known
- The Deck itself: nothing here was measured on one, only the impression in play.
- `tests/pc_profile.py` names the functions that take the processor's time: the drawing thread spends 39 % in the graphics driver (NVIDIA's here, another one on the Deck).
