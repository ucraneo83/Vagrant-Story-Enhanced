# 46. The tower is missing in the last boss's special attack (fixed in build 19)

30 December 2026. Found in the pictures of the story's end (41, w11: 0127, 0137) by comparing the odd-looking beam with the PlayStation.

**On the PlayStation** (`tests/scene_lastboss.lua`, room 27/1, the boss kept at 250 HP so that he uses it): while "Bloody Sin" runs, the broken tower stays in sight: turquoise under the rings, red on the
white sky, and at the end as a dark red shape in front of the vortex and of the beam's foot.

**In ours** (build 17; the attack started with the program's own `action` command, id 181, from a save state of the fight): sky, rings, vortex and beam are there, the tower is not, or only as faint red lines.

**Cause** (found 30 December, two faults in the same drawing code, both rood-boi's):

1. Rings, grids and cloud surfaces of spells are drawn over all of the room (`effect_native.c`, setting `effect_hidden_by_surfaces` = 0, "the game's own never were hidden"). That is not how the PlayStation does it: every piece of such a
   surface has a slot in the ordering table by its distance, and every room polygon in a nearer slot is painted after it. The clouds, far behind the tower, therefore covered it. Checked in the running game (build 17): with the
   setting at 1 the tower is back in every shot (`game/PC-tests/keep/sin/hide.png`).
2. A piece with one corner past the table's far end was left out, although the game had kept it by the mean of its corners. Expected effect: the straight cut edges of the cloud dome.

**Fix** (`pc/apply.py`, "rings, grids and cloud surfaces against the room"): not the setting (it compares distances dot by dot, so a ring on the floor would cut into it), but the game's own order: each piece carries its slot, the room's slot at
every dot is kept already for the characters, and a piece leaves out the dots where the room's own surface lies in a nearer slot. Which pieces are drawn at all is the game's decision. Pieces the game puts before everything stay there.

**Checked in build 19** (Windows, graphics): the attack as the boss does it himself (`tests/pc_lastboss.py`; started by command, as `tests/pc_action.py` does, its first camera shots are not the fight's) beside the PlayStation's pictures: the tower
stands before clouds, vortex and beam in every shot, the dome has no cut edges any more. Four spells in 24/9 with build 18 and 19 picture by picture (`tests/pc_spellpics.py`): the same to the dot, except one explosion right behind a wall. There the
pieces of the blast now go behind the wall one by one, with straight edges, as the PlayStation's order makes them. Hiding every dot by its distance instead was tried: it cut the blast off along the black outer side of the wall, which nobody sees; worse.
