# 31. The modern menus in the game's own artwork (PC build 8, 25 December 2026)

The modern menus looked plain beside the game's own artwork. Seen first: the
modern and the original menus side by side and chose: keep the modern pages, dress them in the original's artwork.

## What the original draws, and where it is

| Part | On the disc | Here |
|---|---|---|
| Sword and cross behind the menus | `MENU/MENUBG.BIN`: 256 colours, then runs of words (`vs_mainMenu_unpackMenubg`), 192 x 240 | enlarged 4 times (cubic) as the game starts; behind Ashley at full strength, behind lists at 62% |
| Row icons, pointer | `BATTLE/SYSTEM.DAT`, first picture (the page at 768, 0): 16 x 16 icons from (0, 96), (120, 128); pointer (32, 48) | MMPX, then cubic, to 48 x 48; chosen row in the gold palette, others teal |
| Row colours | `vs_battle_uiGradientStop`: green (25, 130, 108) to (1, 40, 38), blue (0, 65, 107) to (0, 5, 51) | the row the player is on, the chosen tab, buttons: green |
| Lettering | bitmap fonts; rood-boi matched Asap Condensed at 1.18 times its width ("menu") and Chakra Petch ("info") | names and texts: `AsapCondensed-Bold-Wide.ttf`, made by `pc/widen_font.py`; labels and numbers: Chakra Petch; a shadow, as the original's letters stand on a picture |
| Gauges | HP green to cyan, MP cream to pink | the same |
| Status page | names with orange numbers | the same instead of white diamonds |

Nothing of the game is in our repository: the pictures are read from the player's disc.

## How

`pc/ui_art.cpp`. The menus call ImGui's `AddRectFilled`, `AddRect` and so on in 229 places. `apply.py` turns those calls into `art_fill`, `art_edge`,
`art_multi`, `art_circle`, which decide by the theme colour what is being drawn (ground, panel, row, button, gauge). So all pages follow, and with
**System > Interface > Menu artwork** off (`enh_menu_art 0`) every call goes through as it was.

Behind Ashley's model the picture cannot come from the menu's drawing (it would cover him). The presenter shows a kept picture of the world there;
`vk_present.c backdrop_art` puts the artwork into that image, once per size, instead of copying the world into it for every picture. With the older OpenGL
drawing the ground stays black there.

## Also fixed on the way

- Notes in the item window ("You cannot discard equipped items.") ran out of their window when "Smallest text" makes them larger.
- The map's list of areas ran into the map on a 16:10 picture (the Steam Deck).

## Mistakes the checks found before release

- With the artwork off the game stopped: this ImGui has `AddRect`'s last two values in two orders, and the wrapper passed one of them the wrong way round.
- While the menu opened, the picture behind Ashley was missing for a moment: the first frame of that view has no figure yet and is a bare tile. The menu draws its ground over such a frame.
- The Steam Deck package copied only some folders, not the one with the lettering. `release.sh` copies and compares it now.

## Checked

About 230 pictures of all pages at 1280 x 800 (Handheld) and 1920 x 1080 with menus at 133%, every ability and spell list, chest, container, saves, map, score,
manual, and the opening picture by picture: no cut or overlapping text. With the artwork off the pages are as before. An open menu takes as long as before
(2.2 ms of the graphics card, 0.3 to 0.4 ms of drawing); the very first opening about 10 ms longer. The 15 tests of the rules and settings on the Steam Deck
build are as expected. Not seen on a real Steam Deck. `tests/pc_menupics.py` makes the pictures again.
