-- Free memory: bytes, pieces, largest piece; in the room, with the menu open, and after walking through a door to VS_DEST. Loaded by scene_switch.lua.
local function heap() local start = u32(0x800501AC); local p, sum, n, big = start, 0, 0, 0
    repeat local s = u32(p + 8); sum = sum + s; if s > big then big = s end; n = n + 1; p = u32(p + 4) until p == start or n > 500 or p < 0x80000000; return sum, n, big end
local lo, lob = 1e9, 1e9; local function run2(k) for _ = 1, k do run(1); local s, _, b = heap(); if s < lo then lo = s end; if b < lob then lob = b end end end
run(5); if os.getenv('VS_DEST') then local z1, m1, raw = os.getenv('VS_DEST'):match('^(%d+):(%d+):(.*)$'); local k, p = 1, u32(ROOM + 112); local off = { 0, 1, 5, 6, 7 }
    for v in raw:gmatch('%d+') do w8(p + off[k], tonumber(v)); k = k + 1 end; w8(p + 4, 0)
    local d = doors()[1]; goto_tile(d.x, d.z, function() pin() end); for _ = 1, 900 do run2(1); local z, m = where(); if z == tonumber(z1) and m == tonumber(m1) then break end end; settle(); run2(200) end
local s, n, b = heap(); say('HEAP room', table.concat({ where() }, '/'), 'units', s, 'pieces', n, 'largest', b, 'lowest seen', lo, 'largest piece at worst', lob)
hold('TRIANGLE'); run2(4); hold(); run2(80); for _ = 1, 3 do hold('DOWN'); run2(4); hold(); run2(14) end; hold('CIRCLE'); run2(4); hold(); run2(400)
s, n, b = heap(); say('HEAP data menu open: units', s, 'largest', b, 'lowest', lo, 'largest piece at worst', lob)
