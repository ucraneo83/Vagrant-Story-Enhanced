# Build 17: God mode for test runs

System > Accessibility > **God mode (testing)**, off until the player turns it on, kept in the settings file (`enh_god`). It is there so that many places can be looked at
quickly; it works with the pad like every other row.

| Danger | Original | With God mode |
|---|---|---|
| Hits, spells, traps, instant death | HP and body parts are hurt | no loss; status effects, armor wear and MP loss stay |
| Poison | a loss at every pulse | no loss, the pulse shows 0 |
| Fall into a pit | 20 HP, death at 20 HP or less | no loss, back at the door |
| A Break Art's price | paid in HP | the HP stay |

These are all places where the battle program lowers Ashley's HP. Actors fall on another path too (`vs_field_checkActorTrapAndFallTriggers`), but only enemies and helpers
walk there outside of story scenes. The rules are in `pc/enhanced.zig` (`god`, `shield`, `fallCost`); with the option off each place counts as before.

## Test

`tests/pc_god.py` runs the same dangers with the option off and on, and is part of `tests/pc_all.sh`. Off, each must hurt or kill, otherwise the test would show nothing:

| | off | on |
|---|---|---|
| Six actions of foes, 300 HP | 277 | 300 |
| Poison, 100 HP | 80 | 100 |
| Walking off the edge in room 23/1 with 100 HP | 81, back at the door | 100, back at the door |
| The same with 15 HP | Game Over | 16, back at the door |
| Six actions of foes with 1 HP | Game Over (first version of the test) | 1 |
| 2,646 recorded Break Art prices | paid | not paid; all other recorded numbers unchanged |

Small gains are the game's own slow recovery. The first version of the test only set Ashley down over the pit; he hung in the air and nothing happened, with the option off
as well. He now walks off the edge. Not tested: every kind of trap and every enemy attack one by one; they all go through the same place in the program.
