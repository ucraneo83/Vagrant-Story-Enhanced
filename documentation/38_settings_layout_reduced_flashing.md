# 38. Settings in the shared layout, and Reduced flashing (PC build 16, 29 December 2026)

All the maintainer's PC projects share one order of settings. Only the layout is shared; the code here is this project's own, on rood-boi's option pages.

## Pages

| Now | Before | |
|---|---|---|
| Look | Look | unchanged, first |
| Picture | Display | window, smooth motion, brightness |
| Widescreen | in Display | shape of the picture, scaling |
| Graphics | Graphics | also Soft light effects, Faster light, Fine enlarging (from Enhanced help) |
| Accessibility | new | Reduced flashing; Smallest text (from Interface) |
| Interface, Controls, Bindings | the same | |
| Volume | Audio | |
| Game options | Gameplay | |
| Enhanced balance, Enhanced help | the same | after the game's own options |

The pages' ids and the settings' keys are unchanged, so saved settings and plugins go on working. Reset, resume and quit are the entries that were there.
The original-style Option screen shows the same pages. Colours stay those of the game's own menu; a drawn proposal in the title screen's colours was shown.

## Reduced flashing (`enh_reduced_flash`, off unless the player turns it on; Vulkan only)

The last step of every picture, films included, looks at 8 x 5 overlapping regions, each a quarter of the picture. In each, red, green and blue may fall as the
game wants but rise by at most 0.35 of the full range a second. What is above that is held down along a soft curve, `c a / (a + c (1 - a))`, so details stay.
Each point takes the strictest of the 3 x 3 regions around it. A room of ordinary brightness may appear or fade in after a black picture as it does (below). The modern menus and
displays are drawn afterwards and are not touched. With the option off nothing of this runs. `pc/flash_level.frag`, `pc/flash_apply.frag`, `vk_present.c`.

Judging the channels apart is the idea of recomp-ui's `recomp_flash_guard` (Matthew Stanley, MIT): a flicker between red and blue of the same strength is a
flash as well. None of its code is used.

It is a help, not a medical protection, and the guide says so.

## Measured in the game with the first rule (Windows build, 390 pictures of each scene, one per 1/60 s; `VS_FINE` in `tests/scene_more_pc.py`, `tests/flash_count.py`)

| Scene | Biggest rise of a colour in a region, from one picture to the next | Flashes in the worst second |
|---|---|---|
| 22/6 event 31, off | 0.53 | 3.5 |
| 22/6 event 31, on (finished program) | 0.05 | 1.5 |
| 19/0 event 26 (black to white), off | 1.00 | 1.0 |
| 19/0 event 26, on | 0.02 | 0.5 |

The first version cut brightness off instead of bending it: bright places became flat grey patches with torn edges, and parts of the picture still jumped by
0.11 to 0.16. The pictures showed it, the figures alone did not. `flash_count.py least=N` fails when the first film has no flash: the first try had filmed past it.

Not measured: the cost on a real Steam Deck (a few small passes a picture), and the option in every scene of the game.

## Also found

The base's own checks of the option pages (`ui_settings_probe`, `option_pages_probe`) had not linked since build 8, because Menu artwork was missing from their
stand-ins. Repaired; both pass with the new layout.

Finished program: 16 of 16 rule tests on the Steam Deck build; on Windows the list, the page and the switch in the menu (`tests/pc_uipics.py`, now `tests/pc_settings.py`), and the first scene above
once more. Not played on a real Steam Deck yet.

## Flicker of the whole picture (calculated: `tests/flash_rule.py`)

Quintet ReComps found that a flash guard with a step of 12 of 255 leaves too much of a slow flicker. Of a sudden flicker between black and white ours leaves this
much (full range 1.0):

| Flashes a second | 1 | 1.5 | 2 | 3 | 5 | 7 | 10 | 15 |
|---|---|---|---|---|---|---|---|---|
| Swing left | 0.17 | 0.12 | 0.09 | 0.06 | 0.03 | 0.03 | 0.02 | 0.01 |

A gradual swelling and fading once or one and a half times a second still passes in part; from twice a second on it no longer counts as flashing.

## Ordinary play with the option on (build 16, filmed in the game)

`tests/pc_flashplay.py` films the menu, four changes of room with walking, and Game Over, once with the option off and once on, and counts the pictures in which a
part of the picture is held back by more than 0.04:

| | longest run of held pictures, first rule | rule of build 16 |
|---|---|---|
| Menu, opened and closed | 30 | 0 |
| Rooms 12/0, 39/0, 40/13, 22/4 | 37, 53, 53, 13 | 2, 3, 4, 0 |
| Game Over | 1 | 0 |

A correction made before by calculation alone, on films of the opening, did nothing in these rooms: the game fades in gently at first, so the rule for quick
fades never began; and closing the menu shows a black picture for a moment. What passes now:

- a gradual fade-in (up to 1.5 a second, no jump) when nothing really fell for 0.4 s;
- a quick fade-in out of black, to ordinary brightness, after 0.9 s of calm, for a second at most;
- a cut of the camera (a new shot, a new room, the menu), at most one a second. The smooth motion of the base already finds these cuts (`gpu_hw.c`).

A flash that begins together with a cut can therefore pass once. Holding cuts to a brightness of 0.55 was tried: the figures were fine, but the pictures showed an
ordinary daylight shot of 19/0 coming up yellow and dull for almost a second, so cuts pass as they are.

With the rule of build 16 `flash_count.py` still counts up to 2.5 flashes in the worst second of 22/6 with the option on. They lie after the cut to a bright shot that stays bright: things
moving in front of it change parts of the picture, with the option off as well. The lightning before it rises by at most 0.05 a picture (0.21 with the option off).
