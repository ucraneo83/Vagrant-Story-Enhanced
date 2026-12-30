# Vagrant Story PSX Enhanced 0.14 (test build)

- 0.14: the right stick steers the camera instead of opening first person; code and variables kept apart in memory (possible cause of a freeze in DuckStation, not confirmed).
- 0.13: Phantom Points on Ashley's drawn weapon and shield drain half as fast.
- 0.12: a chain that ends because you pressed the same button twice now says SAME BUTTON!; early is blue, late is gold.
- 0.11: the workshop shows what a combination makes while you choose the second item (hold L1 for the item itself).
- 0.10: the equip lists compare the highlighted item with the one you wear: differences for class and affinity, blue or orange totals.
- 0.9: Ashley's attack spells also do at least 10% of their attack power. Immunities and enemy spells are unchanged.
- 0.8: the weak-hit reason also appears when you aim an attack spell.
- 0.7: quick weapon switch. Hold L2, tap R1 or L1 to choose a carried weapon, let go of L2 to equip it.
- 0.6: when an enemy's defense cancels your hit, the targeting screen says why: RESISTS, IMMUNE TO, WORN WEAPON or TOUGH.
- 0.5.1: internal change only (room for new features). Plays the same as 0.5.
- 0.5: Ashley's weapon wears out 25% more slowly.
- 0.4: Ashley's Break Arts cost less HP (20, 30, 40, 55 instead of 25, 40, 55, 75) and most hit harder. Enemies that use them are unchanged.
- 0.3: the button window for Ashley's chain attacks is about 16% wider, mostly on the early links. Defense timing is unchanged.
- 0.2: Ashley's attacks and abilities build up 20% less RISK. The extra RISK from the 10th chain hit on is unchanged.
- 0.1: Ashley's physical hits do at least 10% of attack power, instead of 1-5, when an enemy's defense cancels them.
  Intended immunities (resistance 100) and enemy damage are unchanged.

Apply 0.14 to the ORIGINAL disc, not on top of an older version.

You need your own disc image: Vagrant Story (USA), SLUS-01040, one .bin, SHA1 `38c63db6c49a06b91d87cd5a4e31b1ec68fe212c`.

Apply with any xdelta3 tool:

    xdelta3 -d -s "Vagrant Story (USA).bin" vs-enhanced-0.14.xdelta "Vagrant Story Enhanced.bin"

Then make a .cue next to it:

    FILE "Vagrant Story Enhanced.bin" BINARY
      TRACK 01 MODE2/2352
        INDEX 01 00:00:00

Result SHA1: `1ebc02a71f5cb64ff4a8ecb521bfe8b8fc08baed`

Memory card saves from the original disc work. Keep the same file name for every version so the emulator keeps using the same card. Emulator save states made with the original disc keep the old code.

## How it was made

**AI disclosure:** what this project adds was written with Claude, an AI model from Anthropic, under the maintainer's supervision.

The code this project adds was built with Claude, from Anthropic, under the maintainer's supervision. The code this project adds may be used by asking for permission and quoting the source.
The patch is built on [rood-reverse](https://github.com/ser-pounce/rood-reverse), a decompilation of the game made by other people (CC0).
