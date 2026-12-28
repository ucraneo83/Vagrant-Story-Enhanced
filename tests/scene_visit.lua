-- Walks through the first door, sent to VS_DEST = "ZONE:ROOM", goes near the enemy of slot VS_SLOT there and films it (pictures every VS_EACH frames, VS_N of them): what an enemy looks like on the PlayStation
assert(loadfile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'))()
local bit = require('bit'); local z1, m1 = os.getenv('VS_DEST'):match('^(%d+):(%d+)$'); z1, m1 = tonumber(z1), tonumber(m1); local slot = tonumber(os.getenv('VS_SLOT') or '2')
wait(3); local p = u32(ROOM + 112); w8(p, z1); w8(p + 1, m1); w8(p + 4, 0)
local d = doors()[1]; goto_tile(d.x, d.z); for _ = 1, 900 do wait(1); if u32(ZONE) == z1 then break end end; say('zone', where()); hold(); wait(150)
local function foe() for _, a in ipairs(actors()) do if a.slot == slot then return a end end end
local e = foe(); for _, a in ipairs(actors()) do say('actor', a.slot, a.x, a.z, a.px, a.pz, a.hp) end; local m = me(); say('me', m.x, m.z)
if e and e.x then local r = goto_tile(e.x, e.z, function() local a, b = me(), foe(); if not b or math.abs(a.px - b.px) + math.abs(a.pz - b.pz) < 420 then return 'near' end end); say('walk', r) end
local function bring() local a, b = me(), foe(); if b and b.ent ~= 0 then for _, o in ipairs({ { 0x1C, -tonumber(os.getenv('VS_BRING')) }, { 0x1E, 0 }, { 0x20, 0 } }) do w16(a.ent + o[1], (u16(b.ent + o[1]) + o[2]) % 65536) end end end   -- (no way there: Ashley is put beside it, VS_BRING units before it)
if os.getenv('VS_BRING') then for _ = 1, 6 do bring(); wait(1) end; wait(60); local a, b = me(), foe(); say('now', a.px, a.pz, a.x, a.z, b.px, b.pz) end
for i = 1, tonumber(os.getenv('VS_N') or '20') do shot('v' .. i); hold(); for _ = 1, tonumber(os.getenv('VS_GAP') or '6') do if os.getenv('VS_SHOW') then local b = foe(); if b and b.ent ~= 0 then local v = u8(b.ent + 8); w8(b.ent + 8, bit.bor(bit.band(v, 0xFA), 2)) end end; wait(1) end end   -- VS_SHOW: an enemy its room keeps hidden is shown
