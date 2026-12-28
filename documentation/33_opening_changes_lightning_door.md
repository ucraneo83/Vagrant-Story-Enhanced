# Build 11: changes of scene, lightning, the door (2026-12-27)

Seen on the Steam Deck: one frame of corruption when the scene changes to the Graylands, text gone for a moment on the credits, lightning that does not convince, and a photo of "The knights are nearly upon us!" with large blocks all over the picture.

| Seen | Cause | Change |
|---|---|---|
| Title card and credits black for 2 pictures, then an old speech bubble on black for 3 ("Agent Merlose.") | When a room is left the game draws two frames with the transition alone. Kind 3 of it draws nothing, so the PlayStation's picture stays. The port drew what the frame before had left in its lists: the background, then the old bubble | those two frames draw nothing for kind 3 (`battle_exec.zig`, `held()`). 25 scripts use it, nearly all in the opening |
| The forest with the HP bar for 12 pictures after the scene with Merlose, before the title | The game darkens the picture it kept. There that picture is black; here the black was a layer over it, and went away | the kept picture is painted black first (`pc_screen_fade_step`) |
| Black speckles on roofs and stone joints while the lightning whitens the picture | The relief's cavities and the shading in corners darkened the finished pixel, flash included | while a sheet covers the screen only the surface is darkened, the flash is added as it is (`scaled.frag`) |
| One plank fills the picture in room 4/0 | The PlayStation never enlarges more than twice (documentation/29, done for characters only). The camera stands 20 units before a half-open door | room polygons wholly nearer than half the lens length are projected and textured as there, in scenes whose near limit is below 64 (`native.geom`, `at_lens`) |

## Two gaps in the earlier audit

- **85 story scripts are not in the port's scene list** (`story.json`), so `pc_scenes.py` and `scene_ref.py` never showed them: the briefing (20/0), Merlose in the Graylands (21/0), the title's idle scenes (1/1 to 5/1), rooms 4/0, 5/0, 6/0, 7/0 and more. `tests/pc_roomfilm.py` and `scene_warp.lua` reach them by room.
- **The emulator's pictures can be wrong for walls near the lens.** The game writes the near limit into its own program code (0x800980FC, 0x80098114). The emulator's fast mode keeps running the old code, so such walls are missing. From a save state it reads the code anew: `VS_SAVE`, then `VS_FLAGS=-interpreter`. The first reference of room 4/0 had no door; the true one has.

## Tests

- `tests/pc_changes.py PORT find|save|film TAG`, then `tests/pc_oddpics.py of_TAG`: every change of scene from New Game on, picture by picture; pictures that do not fit their neighbours.
- Final program: 15 of 15 rule tests on the Deck build; changes of scene 1-0 to 5-0 and both idle ones without an odd picture (build 10: odd at 5 of 5); of 58 pictures of three earlier scenes with walls near the lens 2 changed, both nearer to the PlayStation (9/14, a beam at the left edge). Not measured on a real Steam Deck. Most of the 85 scripts are still to be compared.
- `tests/pc_opening.py`, `tests/pc_openfilm.py`, `tests/scene_idle.lua`: the title left alone, in our version and on the PlayStation.
