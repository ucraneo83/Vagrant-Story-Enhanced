-- The balloon over a foe (vs_battle_actorMarkers, one byte per actor), kinds 1 to 4, a picture of each. The PlayStation side of tests/pc_balloon.py
assert(loadfile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'))()
wait(34); local e = enemies()[1]; if not e then say('no enemy'); return end; say('foe', e.slot, 'marker now', u8(0x800F2260 + e.slot))
for i = 1, 3 do wait(1); shot("own" .. i) end -- as the game itself shows it
for _, k in ipairs{4, 1, 2, 3} do for i = 1, 4 do w8(0x800F2260 + e.slot, k); wait(1); if i > 2 then shot(string.format('k%d_%02d', k, i)) end end end
say('marker after', u8(0x800F2260 + e.slot))
