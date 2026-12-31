# 50. The settings panel all our projects share (PC build 20)

Until build 19 the settings were twelve pages inside the game's System menu. Now they are a panel of their own over the standing game, with the rows, words, look and buttons our projects share, in this game's colours.

| Row | Inside it |
|---|---|
| Picture | Display (window or full screen), Screen, Fullscreen mode, VSync; Look, Graphics, Interface; brightness, smooth motion. No "Window size": the window is sized by its edge |
| Widescreen | shape of the picture |
| Accessibility | Reduced flashing, smallest text |
| Volume | set right in the first list |
| Controls | Keyboard, Controller (each with Standard buttons), Stick dead zone, Menu accepts, camera and stick, Back, and the list of shortcuts |
| Game options | God mode, Enhanced balance, Enhanced help, Plugins, walls, the game's own options |
| Save states | new: slot, what is in it, save now, load now, shortcuts on or off |
| Reset game, Resume, Quit game | were "Quit to title" and "Quit to desktop"; Resume is new |

- **Opening:** Select + Start or Select + L3 held for a quarter of a second, or Escape, anywhere: title, films, scenes, field, fights. Also the entry Settings in the game's System menu and in the original-style Option screen.
- **Buttons:** A/Cross OK, B/Circle back, as they are on the pad, however the game's buttons are bound; Controls > Menu accepts turns them round, here and on the disc screen, and the line at the bottom follows. The game's own menus keep the PlayStation's Circle and Cross. Keyboard: arrows, Enter, Escape. What cannot be taken back is pressed twice.
- **The game stands still** at the same point where it stands when its window has lost the focus, its sound stopped. No button held while the panel opens or closes reaches the other side. A change shows behind the panel at once where the base can draw
  the picture again.
- **Save and load** close the panel first and wait three pictures.
- Page ids and setting keys are the same, so saved settings go on working.
- The window is called "Vagrant Story Enhanced".
- **The start screen** (48) comes at every start; its box "Skip this screen next time", or Game options > Start screen, turns it off.

Code: `pc/enh_panel.c` (rows, buttons, its picture of 384 x 256 dots; it knows nothing of the game), `pc_enh_settings_buttons` in `pc/enhanced.c`, the last sections of `pc/apply.py`. Letters: the public domain font in SDL. Only the layout is shared
with the other projects, no code.

**Checked** without the game: `tests/panel_test.sh`, with the program's real settings and pages: every page and row, twice for Reset and Quit, holding, texts that do not fit (none; help texts of more than three lines come in parts), pictures looked at. The base's own
two checks of the pages with the new layout (`tests/pc_probes.sh`). 

**Checked in the built program** (Windows, `tests/pc_settings.py`, remastered and original menus, pictures looked at): opens on the title, in the field and over the game's own menu with Select + Start, Select + L3 and Escape; the game stands still; every page and
the pages inside; Reduced flashing and God mode; save and load; Resume; a second press for Quit, then a clean end. `tests/pad_panel_test.sh`: a controller made by SDL through the program's own code: the shortcut held, in either order, not with a shoulder button
(the game's own reset), with other bindings; the game sees none of it.

**Found on the way:** the base allows one plugin 16 pages. With Save states there were 17, the plugin with the pages failed, and the built-in list without Look stood in for it; `tests/pc_look.py` and `pc_settings.py` now fail when a plugin fails.
A key pressed and let go within one picture was lost; it counts now. After a key was remapped, the question stayed on the screen for up to a second; it goes at once now.
`tests/pc_remap.py`: a key remapped on the page Keyboard with real key presses, a key that is taken refused, kept in the settings, Standard buttons.

**The finished Windows package** on this PC's screen (`tests/launch_windows.ps1`): start screen without a disc, unpacking, start screen with Play, and with the box set straight into the game.

**Not checked:** on a real Steam Deck; with a real controller; the system's file window behind Choose disc.
