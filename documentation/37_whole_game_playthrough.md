# 37. The whole game played through by script (PC version, build 14)

28 December 2026. 

## What was done
A script plays the PC version with button presses, from New Game to the credits and back to the title screen. It reads the game's own floor
map, door list, event list and story counters, walks, jumps, rides the lifts, opens doors and chests, pulls levers and fights with the
targeting sphere. The game ran without a picture, at about seven to ten times normal speed.

It was first played whole in stretches joined by save states, while the script was being written. Then it was played from New Game in one run without a
save state: 176 different rooms and 48 minutes, up to step 75 in the last cathedral. There the script took a wrong lift (its own mistake, corrected) and
went on to the credits from a save state a few rooms earlier. (The unbroken run followed on 29 December on build 17: 41_playthroughs_build_17.md.)

## The story's own order
- Flag 130 is the story step, 0 to 83.
- Flag 187 numbers the areas from 1 to 38 in story order. Bosses appear only in their time: entering a later area first leaves an earlier boss
  room empty, and its scene then waits for ever for an actor that is not there. A player cannot get there in that order; the first version of the
  script could, because it was helped over walls.
- `tests/play_story.py` holds the route: for each stretch the room, the story step and the area number.

## What the script gets as help (each use is written in its log as HELP)
- Ashley has 999 HP, 500 MP and strength, intelligence and agility 400, and his HP are refilled. So nothing here says how hard the game is.
- Places that need stacked crates, or that the script cannot reach, are passed by setting him down behind them.
- Some keys and sigils are given instead of being fetched. In the run from New Game it needed help about 50 times, a dozen of them at the wrong lift.

## What was not looked at
Pictures and sound (there was no picture and no sound output), optional places off the route, the second game after the credits, and the original
PlayStation version side by side. A real Steam Deck was not used.

## Findings
**No crash, no missing function and no scene that hangs by itself**, from New Game through all 83 story steps to the credits and the title screen.

**One real fault, rare, corrected for build 15.** When the graphics device is lost (a driver fault), the game saves the session, starts again and
goes on. The length of the current room's script section was not part of that save. Every script of the room was then refused, and whatever should
have started one (a foe's fall, a door's answer) started it again at every frame, for ever: the game hung. The length only guards edited scripts, so
it is now set to its largest value after such a restart and set exactly by the next room. `tests/pc_resume.py` checks it (`pc/apply.py`, last entry): build 14 fails
("event running for ever"), build 15 passes. All 16 automatic tests pass on build 15.

## Not faults of the game (the script's own mistakes, kept here because they look like hangs)
- The list of what a foe dropped stays open while something in it does not fit into the bag. Cross, then Yes, leaves the rest behind.
- "The door is rusted" and similar: the door opens later in the story.
- Doors, levers and chests answer to Cross. A chest opens only from its front.
- The door in 9/11 stays open for three seconds after the lever.

## Tools
`tests/play_graph.py` (rooms and doors from the owner's disc), `play_script.py` (events and scripts), `play_flag.py` (which event sets a flag), `play_lib.py`,
`play_story.py NAME - 6000` (the whole game), `play_end.py` (the last fight to the title), `play_map.py`, `play_wait.py` (what a scene waits for),
`play_prof.py` (where the time goes). Data made from the disc stays in `~/vs/play`, outside the repository.
