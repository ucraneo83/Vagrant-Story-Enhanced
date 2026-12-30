# 49. The standard screens

30 December 2026. What a player should find on the first screens, point by point.

| Rule | Here |
|---|---|
| A drawn disc on the start / disc screen | the disc screen (48): our own drawing, no official art |
| The disc as it is or in a zip | 48 |
| The standard menu | the shared layout (38), in this program's own code |
| The screen says how to open the menu | new: while the title menu is up, two small lines below the copyright: which button opens the menu in the game, by its name on the pad or keyboard in use, and where Settings and Quit are |
| Exit game easy to find, also before the game starts | in the game: menu > System > Quit to desktop. New: holding Back / Select on the title screen for 1.2 seconds exits; the disc screen closes with any button |
| One push moves one line | **was wrong:** the left stick counted as a direction above 12,000 of 32,767 and as nothing below it, so a stick that trembled at that point gave up to four pushes. Now a direction, once given, ends only below 7,000. Two controllers never counted twice (one is active), and a key sent along by Steam Input falls together with the stick |

**Checked:** `tests/stick_test.sh` with the program's own function: 4 pushes before, 1 after, up, down, left and right, with a key sent along, and a stick that never rests in the middle gives none.
`tests/pc_title.py` in the built program (Windows), remastered and original look: the two lines are there, a short press of Select changes nothing, holding it ends the game cleanly after 1.6 seconds.
**Not checked:** all of it on a real Steam Deck.
