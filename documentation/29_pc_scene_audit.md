# The first evening on a Steam Deck, and the scene audit (2026-12-24)

A first evening on a real Steam Deck found many faults: until then the PC version's
scenes had been run (no crash, no stop), never looked at next to the original.

## The method now

- **The original is the measure.** `tests/scene_warp.lua` sends the emulated PlayStation (PCSX-Redux, the owner's disc) through a door into any story
  scene with that scene's story flags; `tests/scene_ref.py` films all 43 scenes that start on entering a room (a picture every 10 frames);
  `tests/scene_prologue.lua` plays the opening from power on.
- **The PC version is filmed in the same scenes**: `tests/pc_scenes.py` (the port's own scene player, standing still) and `tests/pc_live.py`
  (while it plays, the smoothed pictures too), at the Deck's size and settings, in the remastered and the original look.
- **`tests/scene_diff.py` lines both up** (dialogue runs at slightly different speeds) and shows the pairs that differ most.
- `tests/pc_menupages.py`: every page of the menu at 1280 x 800, a picture and the game's own layout check (cut, overlapping, off-screen text).
- `tests/pc_intro_song.py`: the opening film's song against the original's rules.

## What was seen on the Deck, cause and change (all in `pc/apply.py`)

| Seen on the Deck | Cause | Change |
|---|---|---|
| The film's song goes on in the title menu | As in the original (TITLE.PRG 22C.c): it is the menu's music, ends by itself 4401 fields after the film's start, at once on New Game or Continue. Measured the same on PC | none |
| A brighter strip at the picture's edge | The rim light's shader counted the picture's edge as a character's outline | no rim there |
| The lightning at the castle and in the Duke's room looks wrong | The flash is a white sheet *behind* the room. The renderer left out every effect that comes before the room's walls; screen-sized sprites were tested at their nearest point (the camera) and covered every wall; the sheet was counted as a lamp; "modern" adding never reaches white | drawn behind the room, tested at its real distance, no lamp, adds as the PlayStation adds |
| The portrait appears suddenly behind the man | The game's images (portrait, city) lie at the drawing table's far end. The room was one mark at the same place, so the images came out on top of it; the balcony in front of the city was lost too | the room's mark a few slots nearer |
| The heading cut off in the menu | Menus at 133 % were taller than the Deck's screen and slid under the tabs | System laid out in the height there is; 111 % on the Deck, everything fits |
| Something fades above the menu when it opens | The field's HP, MP and RISK sliding away behind the menu | gone at once |
| (found from the photos) a 4:3 picture with bars all round | The window opens at 960 x 720 and goes to full screen afterwards; on the Deck that step had no effect | the window has the screen's size from the start, borderless |

## What the audit found besides

| Where | Fault | Change |
|---|---|---|
| The vision in "The tale of Lea Monde", the forest, the boy's memory and others | The trail effect (a tinted or enlarged copy of the picture over the scene) was missing: the game keeps its place as 4096, which the PlayStation's chip reads as 0 | places wrapped to 11 bits |
| "Merlose arrives" and others: a person right at the lens | True perspective put the camera inside the person. The PlayStation never enlarges more than twice (its division stops at half the lens length) and its shots are framed with that | the same limit for characters (not for the free camera) |
| Effects in the original look | Blended as light ("modern") | the original look adds as the PlayStation; "Soft light effects" on the Enhanced help page |
| "The Crimson Blades spot Ashley" (room 9/8): the soldier with his back to us broke into tiles or vanished | The game's screen blur: models near the lens are drawn into a picture of their own and laid back softened, in 32-pixel tiles. Nothing emptied the depth of that picture, so the model was hidden by itself of the frame before; only its moving outline came through | that picture's depth emptied once a table (`surfaces_aside`) |
| Trail effect: a bright last line at the bottom | In the original too, but a television's edge hid it (the copy is 223 lines high) | the copy one line higher |
| Displays drawn by a plugin (HP, MP, chain words) could be off for some seconds after a stall | A plugin's call may take 4 ms by the clock; a busy computer goes over it without the plugin's fault | 100 ms; the count of instructions still stops a plugin that hangs |
| Wide picture (the Deck's), builds 1 and 2: people blurred close to the lens cut off by a straight edge and a sixth too narrow | The blur's tiles were taken for ordinary 2D and squeezed into the 4:3 middle, though their picture already holds the wide view | taken as a copy of the screen |
| Wide picture, builds 1 and 2: the white haze round visions torn into pieces | Each piece was placed by its own size and position | all of it spread over the view; the one-pixel hole at the sides closed |
| Builds 1 to 3: fades to and from black or white left rooms and people lit, or people stood in the dark without a room | The game's fade was handed to the renderer with the original menus only; 3D is faded by that number | handed on whichever the menus |

`tests/wide_edges.py` finds effects that stop at the old 4:3 borders; `tests/pc_liverun.py` plays scenes one after another at normal speed.

## Checks on build 2 (2026-12-24)

- 41 entry scenes filmed again in the original look and laid beside the PlayStation's pictures; the pairs that differ most were looked at. What is left differs in time
  (a flash at its peak, a word further), in the fight that starts when nobody plays, or because the PC draws more (floor under the lens). This was done just
  before the last change (the plugins' time).
- 62 menu pages at the Deck's size: 0 texts cut, overlapping or off the screen. Abilities and Magick are not in it: the save used is too early for them.
- `tests/pc_all.sh`, all 15 tests on the Linux build: as expected.
- The Deck folder itself: start, saved game, room and menu without graphics; the soldier's scene drawn by a software Vulkan driver.

## Checks on build 4 (2026-12-25)

- 41 entry scenes filmed in the Deck's look and size (1077 pictures): looked at in small, searched for effects ending at the 4:3 borders (`wide_edges.py`) and for
  pictures much darker or brighter than the original look (`look_compare.py`); the ones that stood out were looked at and are other moments of the same cut or fade.
- `tests/pc_all.sh`: all 15 tests as expected. Deck folder: start, saved game, room, menu, without graphics. The pictures are from the Windows program of the same source.

## Build 5 (2026-12-25): every scene to its real end, next to the PlayStation

All 62 scenes were filmed to their end in the Deck's look, and those that could be started on the emulated PlayStation there too (45 of them; `scene_warp.lua` VS_EVENT starts
a scene that a trigger starts). `tests/wide_ref.py` pairs the pictures. What that and the tests around it found:

| Seen | Cause | Change |
|---|---|---|
| Rare: a scene dark with only the people lit, bubbles without paper or letters (evening of 24 December, and once in the long film) | The "Now loading" picture comes only when a load lasts longer than half a second. It emptied the *whole* texture memory first, also the letters, bubble paper and effect pictures the load had already brought. A slow disk or a busy computer is enough; a new game and a loaded save take the same way | only the two frame buffers are emptied (everything was, when the load began) |
| The memory in room 17/0 tinted green | `vs_effects_setScriptRegister`: the port read the value before the register's number, the PlayStation's code (0x800D4AEC) the number first; the effect's second stage got wrong numbers | order as in the machine code; `tests/call_order.py` compares the order of calls of 491 functions, no other real difference |
| Window bars in front of the couple (32/6), a black wall in the chapel (34/0) | The PlayStation drops polygons right at the lens (larger than its chip can draw, or stretched by its division limit) and shows what is behind | the same polygons are drawn behind everything: the hole shows the room as on the PlayStation, the floor under the lens stays closed |
| The circle under Guildenstern steady green instead of blue and teal, pulsing | The remaster's list of glowing pictures lit the picture's own colour and left out the colour the game paints it with | circles, crates and glyphs glow in the game's colour; none of this glow in the original look |
| Original look: a white wall at the lens in every second picture (software driver) | Flat mapping left to the driver | computed by the shader itself |
| Menu on the Deck: Ashley, Abilities and Magick slid by up to 67 pixels under the tabs | 111 % was still too large for these pages; Abilities and Magick had not been seen (the save is too early) | 100 % on the Deck (settings of older builds are changed once); the Ashley page uses its 4:3 arrangement on 16:10 |
| Forest (zone 40): the rims of the rooms blue-white with a hard edge instead of fading into the grey sky | The fade is painted into the textures, down to exactly the sky's grey; the remaster's moon and sky light came on top of it | in rooms with a flat backdrop the added light dies out as a surface comes near the backdrop's colour |
| No round shadow under Ashley and the enemies in the remastered look | Two causes: what the PlayStation subtracts was subtracted as light (takes nearly nothing away in the dark), and the shadow shrank to a spot as soon as a lamp cast real shadows | "Soft light effects" only for light that is added; the PlayStation's shadow always |
| After long play: the names of spells and Break Arts in the bar at the bottom with letters out of place ("S  pdd  :") | The store of finished letter pictures was full. The game's own drawing empties it then, the pass that draws this text could not: new letters fell back to the original's even cells among the modern font's | emptied at the start of the next frame, and ahead of time when nearly full. With the store declared full (ROOD_TEST_ATLAS_FULL) 9 of 9 pictures are wrong without the change, 9 of 9 right with it |
| Modern font: "Now speak!", "T-Truly I do not know": no commas | They were there, slid under the wide letter before them (letters are kept apart row by row, a comma lies below) | comma, full stop, colon and semicolon start after the letter's right edge |

The effect order (second row) also repaired the last scenes (room 27/0: the ball of light, the white picture with the shield, the red sword with lightning came one shot too early or not at all).

Checked and right as it is: a darker square on the floor in the doorway of room 9/6, black tops of felled trees in the forest, the wipe of the title "Lea Monde": all the same on the PlayStation.
Kept on purpose: the lilies in front of the lens in room 10/0; the PlayStation loses them to its near limit but for two scraps of a leaf.

`tests/pc_roompics.py` takes three pictures of each of the 364 rooms that can be entered, in either look, `tests/rooms_compare.py` lays them side by side. The scenes had shown neither the forest nor the shadows
clearly: ordinary rooms are now part of the check.

`tests/pc_startloop.py` starts scenes again and again and looks for the interface pictures in the texture memory (mode=delay moves "Now loading" to other moments);
the program before the change failed 8 times in about 1700 starts. With a pause of 0.6 s built in right after these pictures "Now loading" fell between them and the room in
40 of 40 starts, and nothing was missing. `tests/pc_menupages.py ... unlock` shows Abilities and Magick with everything learned.

### Checks on build 5

- All 62 scenes to their end in the Deck's look (about 4000 pictures), four times while the faults above were fixed, each film compared with the one before; the last one with the released program.
- 55 of the 62 scenes next to the PlayStation's pictures. Not there: 70/0 (twice), 27/1 (one of two) and the dream of room 27/0, which do not start on the emulator this way; hardly: three of a few seconds (15/0 twice, 9/11).
- 364 rooms, three views each, Deck's look against original look (1092 pairs).
- 98 menu pages at the Deck's size, Abilities and Magick among them: nothing cut, nothing slides.
- Starts: 2400 with "Now loading" at another moment each, 0 without the interface pictures.
- `tests/pc_all.sh` (Linux build): 15 of 15 as expected. Tour without graphics: 364 rooms, none stopped the game.
- Speed on a GTX 1650 without a limit, Deck's settings: the boss room 24/15 65 to 72 pictures a second, like other rooms.

### Build 6: the seven scenes without PlayStation pictures

All seven are filmed on the emulated PlayStation now, so all 62 scenes are compared. 15/0 (twice) and 9/11 really last only a few seconds; 27/1 and 70/0 match shot for shot (70/0 is one scene under two
numbers). The dream after the last fight does not start by a jump to its trigger, there or here (black in the scene viewer); it was started out of the running fight on both. It showed two faults:

| Seen | Cause | Change |
|---|---|---|
| Lightning in front of the cathedral's tower instead of behind it | Beams, trails and ribbons were laid over the finished picture; the PlayStation sorts them among the walls by distance | those the game sorts by their distance are hidden by nearer walls; those it puts on top on purpose stay on top |
| No rain in zone 27 (the last fight and the dream) | Drops under a roof are left out, and the painted dome of clouds, a piece of the room, counted as a roof: 72,115 of 72,369 drops hidden | a piece that spans the room and rises far above everything else is the sky. Of four rainy rooms looked at only zone 27 and the door scene 25/4 (same place) have one |

Checked: ten scenes with beams, trails or rain filmed again; of 292 pictures compared with build 5, 276 are unchanged, 16 differ by the rain, the lightning's random shape and the random spells.

## Open

- The scene viewer stops after some 32 restarts in the middle of an attack's effect: each leaves one of the game's 32 load slots taken (a scene cannot be left there in normal play).
- In the very dark dungeons (zones 52 and 56) the torches over the doors light the floor and Ashley more warmly than the original; the remaster's live light, left as it is.
- All 62 scenes now have PlayStation pictures (build 6, below).
- Not tried on a real Deck since the changes: the window's size at the start, the menu's size.
