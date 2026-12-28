# 32. Gear comparison, Auto equip, particles, drops, the ghost (PC build 9, 25 December 2026)

All from a play test of builds 7 and 8 on a Steam Deck.

## 1. Comparing gear

Build 7 drew the change inside the gauge: the lost part of a +2 stood in red on the "+" side, and the lines got shorter while comparing. Neither could be read.
Now (`bars` in `ui_equip_draw.cpp`, replaced by `pc/apply.py`):

- The gauge shows only the value of the piece looked at. Its length, its middle and its scale (the largest value of all gear in the bag) never change.
- Better and worse have a column of their own, an arrow and a number, and are counted at the top of the card. Green and red mean nothing else there.

## 2. Auto equip

A third page of the Equipment tab (`pc/enh_auto.inc`, `pc/enh_auto_draw.inc`): Attack, Magic, Defense; Blunt, Edged, Piercing; and one style against each kind of foe. The card
shows attack, magic, defense and magic defense now and after, and what goes on and comes off, before anything happens. "Put back" returns the gear worn before.

The choice uses the terms of the game's own rules (`physical_attack_damage.zig`, `get_magic_attack_damage.zig`): strength or intelligence, damage type, class, the weapon's best affinity,
wear. Phantom Points are left out (they change in every fight). With equal scores what is worn stays.

`tests/pc_auto.py` puts on every weapon with every accessory, every shield and piece of armor through the menu, and lets the game's damage routines (RPC `enh_probe`) judge.

## 3. Particles slowed the game down

Criticals, spells, learning a spell, chain abilities. Three causes, all in rood-boi, none visible on a fast computer:

1. Before every group of particles the renderer went through all polygons of the whole effect to see whether their textures are current: twice the particles, four times the work, for every one
   of the 60 pictures a second. The answer is now kept until a texture is written (`tex_list_pure`).
2. Every particle's pose and vertices were worked out three times (outline, solid texels, glowing texels) and all its settings sent twice (`vk_draw_translucent`). Now once; the second draw sends only what differs.
3. The soft light's pictures and programs were made at the first glow: 30 ms in one go. Now when the game starts.

The drawing thread during Heal, same computer, one run after the other: **11.6 ms before, 5.4 ms after** for a picture. The pictures are the same: the program's own audit (`ROOD_TEX_CHECK=1`) checked 689,634
remembered answers, none wrong. Measure again with `tests/pc_effects.py` and `tests/pc_profile.py ... spell=Heal`.

## 4. Drops and chests

The scene stays in sight: dark only at the edges and behind the words, blue and green rows as the original's, the list no wider than needed, and it slides in from both sides in about a quarter of a second.

## 5. The ghost of the abandoned mines

It is two bodies in one place: `1B.SHP`, solid, with a shimmer made of one scrolling line of colours, and `1A.SHP`, see-through, with the real skin, before it. The original sorts them by marks on their polygons (12 steps back and 4);
rood-boi goes by true depth, where they are equal, and the solid one hid the other: a striped figure. A model whose polygons are all marked back now counts as that much further away. Of the 202 models on the disc five
carry a mark on every polygon: 1A, 1B and CE (the ghosts), 45 and 48; all others stay as they were.
Reference: `tests/scene_warp.lua` with `VS_DEST=13:4 VS_EVENT=8193` on the PlayStation program, `tests/pc_roomevent.py PORT 13/4 1 900 30` here.

## Checked

- Auto equip: two sets of random gear, 56 checks each, all right, judged by the game's damage routines; "Put back" brought the old gear back every time. The switch-off case (no weapon of a kind) does nothing.
- Particles: the same spell in build 8 and 9, 15 pictures: fewer pixels differ (at most 113 of 1,024,000) than between two runs of build 9 itself.
- The ghost's event, 660 ticks, against the PlayStation's pictures. Models 45 and 48 were not seen in play.
- The 15 tests of the rules and settings on the Steam Deck build. Nothing was measured on a real Steam Deck.

## Build 10: the build number in the menu

On 27 December build 9's faults seemed to be still there; the photos showed build 8 (middle line moving, no arrows, no Auto equip page). Nothing in the game said which build it was. Now "BUILD n" stands at the bottom left of the menu's pages. `apply.py` takes the number from the first entry of README_PLAY.txt, so the two cannot differ.
