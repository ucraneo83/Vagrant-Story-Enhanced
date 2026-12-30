# 44. A save state made with a window open (for build 18)

30 December 2026. Found while looking through the pictures of the story (41, w5) and by the test written for it. Only for players who switch on "Save states" (off by default).

**What a player saw** (build 17, `tests/pc_menustate.py`), after saving with a window open and loading, in the same game or after a new start:

| Window | Build 17 | Whose |
|---|---|---|
| Menu, page Ashley | works, but the picture behind Ashley (sword and cross) is missing | ours |
| Chest | **the window is gone and the game waits for it for ever**; only loading another state or save helps | rood-boi |
| Chest open, a state from the room loaded | the window stays over the room | rood-boi |
| Storage container, its first question | the question is not seen; Cross still closes it | rood-boi |
| Map, save screen | the original screens show instead of the modern ones; both work and close as they should. Left as it is: rood-boi's own way | - |

The PlayStation game's own saves were never touched by any of this.

**Cause.** The state holds the game's side of a window. The window itself belongs to the program and is not in the state. The menu puts itself back; the chest and the question did
not. The menu's artwork is drawn into a picture kept of the room, and after loading no room had been shown yet.

**Correction** (`pc/apply.py`): the loads are counted; after one, a chest session shows its window afresh with the list as it was in the state, and a window without a session closes
(`loot_bridge.c`, `menu_bridge.c`, `snapshot.c`). The question's frame is put back as rood-boi does it for the container's lists (`container_bridge.c`). The artwork is drawn even when
no picture has been kept (`vk_present.c`).

**Tested** on Windows with graphics, `tests/pc_menustate.py`, in the same game and from the title screen of a new one: menu, chest and container fail on build 17 (up to 5 of 5 checks) and pass on build 18
(5 of 5 each): the window is as it was saved, and closing it leads back to the room. The test also loads a state of the room while the window is open.
