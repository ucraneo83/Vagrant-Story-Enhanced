-- Jumps to VS_DEST, gets past the scene, then aims at the strongest enemy and prints the game's own preview for every body part.
local bit = require('bit'); assert(loadfile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'))()
local z1, m1, raw = os.getenv('VS_DEST'):match('^(%d+):(%d+):(.*)$'); local STR = tonumber(os.getenv('VS_STR') or '130')
local function pin() local a = me(); if a and a.st ~= 0 then w16(a.st + 26, 999); w16(a.st + 24, 999); w16(a.st + 34, STR); w16(a.st + 32, 0); for i = 0, 5 do local l = a.st + 920 + 220 * i; if u16(l + 2) ~= 0 then w16(l + 2, 500); w16(l, 500) end end end end
local function run(n) for _ = 1, n do wait(); pin() end end
local function press(b, k) hold(b); run(4); hold(); run(k) end
run(3); local p = u32(ROOM + 112); local k, off = 1, { 0, 1, 5, 6, 7 }; for v in raw:gmatch('%d+') do w8(p + off[k], tonumber(v)); k = k + 1 end; w8(p + 4, 0)
local d = doors()[1]; goto_tile(d.x, d.z, function() pin() end); for _ = 1, 900 do run(1); local z, m = where(); if z == tonumber(z1) and m == tonumber(m1) then break end end; settle()
local function big() local b; for _, e in ipairs(enemies()) do if not b or u16(e.st + 26) > u16(b.st + 26) then b = e end end; return b end
local quiet = 0
for i = 1, 60 do run(30)
    if i % 10 == 9 and not big() and u8(0x800F196C) == 1 then      -- some bosses appear only once Ashley walks in
        local w, h = grid(); goto_tile(math.floor(w / 2), math.floor(h / 2), function() pin(); if big() then return 'seen' end; if FRAME > 5200 then return 'late' end end) end if i % 8 == 0 then shot('scene') end; if u8(0x800F196C) == 1 and big() then quiet = quiet + 1 else quiet = 0; press('START', 10); press('CIRCLE', 10) end; if quiet > 3 then break end end
local b = big(); say('room', table.concat({ where() }, '/'), 'state', u8(0x800F196C), 'enemies', #enemies(), b and ('target hp ' .. b.hp .. ' str ' .. u16(b.st + 34)) or 'none'); shot('ready')
if not b then return end
for try = 1, 25 do
    local a, m, e = me(), me(), big(); if not e then break end
    if u8(0x800F196C) == 1 and u32(a.ptr + 32) == 0 then press('CIRCLE', 50) end
    if (e.px - m.px) ^ 2 + (e.pz - m.pz) ^ 2 > 700 * 700 then for _ = 1, 60 do e, m = big(), me(); if not e then break end; steer(e.px - m.px, e.pz - m.pz); run(2) end; hold(); run(4) end
    for o = 0x38, 0x3A do w8(a.st + o, 40) end                       -- long reach, so aiming works from anywhere near
    press('CIRCLE', 60)
    if u8(0x800F196C) == 2 then
        local D, t, seen = u32(0x800F19CC), {}, 0; local n = u8(D + 0x2C00)
        for i = 0, math.min(n, 23) - 1 do local x = D + 0x29C0 + 24 * i; if u8(x + 9) == e.slot then t[#t + 1] = s8(x + 10) .. ':' .. u16(x + 12) .. '/' .. u16(x + 14) end end
        if #t > 0 then say('PREVIEW hp', u16(e.st + 26), 'part:damage/chance', table.concat(t, ' ')); shot('aim'); return end
        press('CROSS', 30)
    else run(25) end
end
say('no preview'); shot('end')
