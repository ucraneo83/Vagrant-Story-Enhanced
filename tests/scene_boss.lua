-- Jumps to VS_DEST, gets past the scene, then attacks with plain hits until the strongest enemy falls. Ashley: VS_STR, HP pinned.
local bit = require('bit'); assert(loadfile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'))()
local z1, m1, raw = os.getenv('VS_DEST'):match('^(%d+):(%d+):(.*)$'); local STR = tonumber(os.getenv('VS_STR') or '130')
local function pin() local a = me(); if a and a.st ~= 0 then w16(a.st + 26, 999); w16(a.st + 24, 999); w16(a.st + 34, STR); w16(a.st + 32, 0); for i = 0, 5 do local l = a.st + 920 + 220 * i; if u16(l + 2) ~= 0 then w16(l + 2, 500); w16(l, 500) end end end end
local function run(n) for _ = 1, n do wait(); pin() end end
local function press(b, k) hold(b); run(4); hold(); run(k) end
run(3); local p = u32(ROOM + 112); local k, off = 1, { 0, 1, 5, 6, 7 }; for v in raw:gmatch('%d+') do w8(p + off[k], tonumber(v)); k = k + 1 end; w8(p + 4, 0)
local d = doors()[1]; goto_tile(d.x, d.z, function() pin() end); for _ = 1, 900 do run(1); local z, m = where(); if z == tonumber(z1) and m == tonumber(m1) then break end end; settle()
local function big() local b; for _, e in ipairs(enemies()) do if not b or u16(e.st + 26) > u16(b.st + 26) then b = e end end; return b end
local quiet = 0
for i = 1, 60 do run(30); if i % 8 == 0 then shot('scene') end; if u8(0x800F196C) == 1 and big() then quiet = quiet + 1 else quiet = 0; press('START', 10); press('CIRCLE', 10) end; if quiet > 3 then break end end
local b = big(); say('room', table.concat({ where() }, '/'), 'state', u8(0x800F196C), 'enemies', #enemies(), b and ('target hp ' .. b.hp .. ' str ' .. u16(b.st + 34)) or 'none'); shot('ready')
if not b then return end
local slot, max, hits, dmg, t0, tries = b.slot, b.hp, 0, 0, FRAME, 0; local hp = b.hp
local function look() pin(); for _, e in ipairs(actors()) do if e.slot == slot then if e.hp < hp then hits = hits + 1; dmg = dmg + hp - e.hp; hp = e.hp; if hits == 1 then shot('hit') end elseif e.hp > hp then hp = e.hp end; return e end end end
while FRAME - t0 < tonumber(os.getenv('VS_TIME') or '9000') and hp > 0 do
    local e = look(); if not e or e.dead ~= 0 then break end; local m = me()
    if u8(0x800F196C) == 1 and u32(m.ptr + 32) == 0 then hold('CIRCLE'); for _ = 1, 4 do wait(); look() end; hold(); for _ = 1, 50 do wait(); look() end end
    m = me(); local r2 = (e.px - m.px) ^ 2 + (e.pz - m.pz) ^ 2
    if r2 > 330 * 330 and u8(0x800F196C) == 1 then steer(e.px - m.px, e.pz - m.pz); wait(); wait()
    elseif u8(0x800F196C) == 1 then
        hold(); wait(); tries = tries + 1; hold('CIRCLE'); for _ = 1, 4 do wait() end; hold(); for _ = 1, 44 do wait(); look() end
        if u8(0x800F196C) == 2 then hold('CIRCLE'); for _ = 1, 4 do wait() end; hold(); for _ = 1, 130 do wait(); look(); if u8(0x800F196C) == 1 then break end end; if u8(0x800F196C) == 2 then tap('CROSS', 4, 20) end end
    else hold(); wait(); look() end
end
hold(); say('RESULT hits', hits, 'damage', dmg, 'of', max, 'left', hp, 'swings', tries, 'frames', FRAME - t0); shot('end')
