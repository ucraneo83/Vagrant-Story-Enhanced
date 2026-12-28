-- Uses a build whose free space is filled with 0x5A and watches it while playing. VS_PART: menus | magic | rooms
local bit = require('bit')
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local part, T, B0, B1 = os.getenv('VS_PART'), 0x8004B9DC, 0x800F5E40, 0x800F9800
local hurt, n = nil, 0
local function check(tag)
    for a = B0, B1 - 4, 4 do if u32(a) ~= 0x5A5A5A5A then if not hurt then hurt = a; say('OVERWRITTEN', string.format('%08x', a), 'during', tag) end; return end end
    n = n + 1
end
local label = 'start'
local function run(k) for i = 1, k do wait(); if FRAME % 15 == 0 then check(label) end
    local a = me(); if a and a.st ~= 0 and a.hp > 0 then w16(a.st + 26, 999); w16(a.st + 24, 999); w16(a.st + 30, 999); w16(a.st + 28, 999) end
    for _, e in ipairs(enemies()) do w16(e.st + 26, 999); w16(e.st + 24, 999) end end end
local function press(b, after) hold(b); run(4); hold(); run(after) end
run(3)
if part == 'menus' then
    for i = 0, 9 do
        label = 'main menu ' .. i; press('TRIANGLE', 70); for _ = 1, i + 1 do press('DOWN', 10) end
        press('CIRCLE', 110); shot(label); press('DOWN', 20); press('CIRCLE', 60); for _ = 1, 5 do press('CROSS', 40) end
    end
elseif part == 'magic' then
    for i = 54, 96 do w8(T + 52 * i + 13, bit32or(u8(T + 52 * i + 13), 0x80)) end; for i = 188, 191 do w8(T + 52 * i + 13, bit32or(u8(T + 52 * i + 13), 0x80)) end
    if u32(me().ptr + 32) == 0 then press('CIRCLE', 60) end
    for i, k in ipairs({ { 'CIRCLE', 1 }, { 'DOWN', 1 }, { 'CIRCLE', 3 }, { 'TRIANGLE', 1 }, { 'DOWN', 4 }, { 'SQUARE', 1 }, { 'CROSS', 2 }, { 'CIRCLE', 5 } }) do
        label = 'L2+' .. k[1] .. ' row ' .. k[2]; hold('L2'); run(6); hold('L2', k[1]); run(4); hold(); run(70)
        for _ = 1, k[2] do press('DOWN', 14) end; press('CIRCLE', 80); shot(label); press('CIRCLE', 60); for s = 1, 7 do run(50); if s == 3 then shot(label) end end; press('CROSS', 30); press('CROSS', 30)
    end
else
    local seen = { ['9:16'] = true }   -- forward only
    local function guard() if FRAME % 15 == 0 then check(label) end; for _, a in ipairs(actors()) do if a.st ~= 0 and a.hp > 0 then w16(a.st + 26, 999); w16(a.st + 24, 999) end end end
    for r = 1, 9 do
        local z, m = where(); seen[z .. ':' .. m] = true; label = 'room ' .. z .. '/' .. m; bad = {}
        local n0, p, fwd, near = math.floor(u32(ROOM + 16) / 12), u32(ROOM + 112), nil, nil
        for i = 0, n0 - 1 do local a = p + 12 * i
            if not seen[u8(a) .. ':' .. u8(a + 1)] then fwd = fwd or a end
            local t = u16(a + 2); local x, y = bit.band(t, 31), bit.band(bit.rshift(t, 5), 31); local q = path(x, y); if q and (not near or #q < near[2]) then near = { a, #q, x, y } end
        end
        if not (fwd and near) then say('no way on from', z, m); break end
        local dz, dm = u8(fwd), u8(fwd + 1)
        if near[1] ~= fwd then for _, o in ipairs({ 0, 1, 5, 6, 7 }) do w8(near[1] + o, u8(fwd + o)) end end   -- nearest door now leads where the blocked one does
        for _, o in ipairs({ 4 }) do w8(near[1] + o, 0) end                                                    -- and is unlocked
        local res = goto_tile(near[3], near[4], guard); local went
        for _ = 1, 400 do run(1); local z2, m2 = where(); if z2 ~= z or m2 ~= m then went = true; break end end
        say('from', z, m, 'to', dz, dm, res, went and 'entered' or 'NOT entered'); if not went then break end
        settle(); run(60); check(label); shot(label)
    end
end
check('end'); say(part, 'checks', n, hurt and 'DAMAGED' or 'free space intact'); shot('end')
