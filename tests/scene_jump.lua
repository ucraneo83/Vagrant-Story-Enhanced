-- Walks through the nearest door after pointing it at VS_DEST (zone:map:door bytes), then stays there a while, watching the filled space.
local bit = require('bit'); dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local z1, m1, raw = os.getenv('VS_DEST'):match('^(%d+):(%d+):(.*)$'); local bytes = {}; for v in raw:gmatch('%d+') do bytes[#bytes + 1] = tonumber(v) end
local hurt, n = nil, 0
local function check() for a = 0x800F5E40, 0x800F97FC, 4 do if u32(a) ~= 0x5A5A5A5A then hurt = hurt or a; return end end; n = n + 1 end
local function guard() if FRAME % 15 == 0 then check() end; for _, a in ipairs(actors()) do if a.st ~= 0 and a.slot == 0 and a.hp > 0 then w16(a.st + 26, 999); w16(a.st + 24, 999) end end end
local function run(k) for _ = 1, k do wait(); guard() end end
run(3); local p = u32(ROOM + 112); for i, o in ipairs({ 0, 1, 5, 6, 7 }) do w8(p + o, bytes[i]) end; w8(p + 4, 0)
local d = doors()[1]; local r = goto_tile(d.x, d.z, guard); local z0, m0 = where()
for _ = 1, 900 do run(1); local z, m = where(); if z == tonumber(z1) and m == tonumber(m1) then break end end
settle(); run(900); if u32(me().ptr + 32) == 0 then hold('CIRCLE'); run(4); hold(); run(120) end; run(300)
local z, m = where(); say('asked', z1, m1, 'now in', z, m, 'actors', #actors(), 'checks', n, hurt and string.format('OVERWRITTEN at %08x', hurt) or 'intact'); shot('room')
