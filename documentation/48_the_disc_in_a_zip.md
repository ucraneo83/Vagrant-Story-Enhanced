# 48. The disc as it is or inside a zip

30 December 2026. The player's disc is accepted as it is or inside a zip and found by its checksum, on Windows and on the Steam Deck.

Until build 18 the disc had to be `disks/SLUS-01040.bin`. That file is still used first, without another look, so nothing changes for a folder that works. When it is not there (`pc/enh_disc.c`), the files in `disks` and beside the program are looked at:

- one file of the disc's size, any name: read through once, used where it lies when its CRC32 is EB695A2E;
- a zip: its directory names the CRC32 of what is inside, so the right one is known without unpacking; it is unpacked to `disks/SLUS-01040.bin` once;
- numbered parts (`.001`, `.002`, ...), loose or each in its own zip (for discs kept that way): joined.

Unpacking goes to a `.part` file that gets its name only when the checksum of what was written is right. Not enough room, a damaged zip, a missing part, another disc: the player reads which file it was and what is wrong; nothing of his is
changed or deleted.

**The disc screen** (`pc/enh_disc_window.inc`): while it works, our own drawing of a disc turns above a bar, and closing the window stops the work. When
there is no usable disc: the dashed outline of one and what is wrong. Any key, mouse or controller button closes it; when the files in `disks` change it looks again, so the game starts by itself once the disc has been copied in. No artwork or
logo is used. It is drawn by the processor alone, before the graphics card is set up. It only appears when there is something to do; a normal start goes straight to the game.

**From build 20 on** the screen without a disc is a start screen in the settings' look: the game's name, the outline of a disc, what is missing, Choose disc (the system's window for files), Play (looks again), Exit game, how to open the menu;
keyboard, controller, mouse and finger; A/Cross accepts, B/Circle goes back, or the other way round as set. A chosen file may lie in any folder, its other parts beside it; a loose disc stays where it is and is found again at the next start.
With a disc the same screen comes at every start with Play, Exit game and a box "Skip this screen next time" (`pc/user/start.txt`; back under Settings > Game options > Start screen). Without a disc it comes in any case. A program that a test
plays (`ROOD_RPC`) goes on by itself.

**Checked:** `tests/disc_test.py`, 27 cases with a small stand-in for the disc, under the compiler's memory checks; compiled for Linux and Windows. `tests/disc_window_test.sh`: the screens as pictures (looked at in
1280x800, 800x500 and 1920x1080) and the window's answers to key, mouse button, controller button, closing and a new file, without a real screen.
**The finished Windows package**, unpacked into an empty folder on a Windows 11 PC (`tests/launch_windows.ps1`): the screen without a disc appears; the real disc, copied in as four zips while it is open, is noticed and ready
10 seconds later; the game starts by itself and shows its first logo, and does so again on the next start. That run was very slow, 5 to 6 pictures a second: nobody was at the PC, and Windows itself refreshed its desktop only 3 to 4
times a second then (measured apart from the game). Build 18 was as slow there, and without a visible window the game ran at full speed. The title screen was not reached in that check; it was seen with the same program without a visible window (49).
**Build 20** in the same check: the new start screen, a disc in one zip, ready after 10 seconds.
**Not checked:** the speed in a visible window on a PC in use, and the disc screen on a real Steam Deck in Gaming Mode. Zips with a password, zip64 archives over 4 GB, .7z, .rar and .chd are not supported (.7z and .rar get the message that no disc was found).
