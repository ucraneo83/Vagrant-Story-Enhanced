-- Many swaps in a row with the heap's free list watched. VS_MODE: sheathed | drawn | shield | enemy. Loaded by scene_switch.lua.
local mode, N = os.getenv('VS_MODE'), tonumber(os.getenv('VS_SWAPS') or '60'); math.randomseed(#mode * 7 + tonumber(os.getenv('VS_SEED') or '0'))
local function heap()   -- free bytes and pieces, from the allocator's own ring list
    local first = 0x800501AC; local start = u32(first); local p, sum, n = start, 0, 0
    repeat sum = sum + u32(p + 8); n = n + 1; p = u32(p + 4) until p == start or n > 500 or p < 0x80000000; return sum, n
end
run(5); local K = { os.getenv('VS_NINE') and { 9, 85, 85 } or { 1, 1, 1 }, { 3, 25, 28 }, { 4, 35, 35 }, { 5, 51, 55 }, { 6, 57, 57 }, { 7, 63, 63 }, { 8, 72, 72 } }
for i, k in ipairs(K) do give(i + 1, k[1], k[2], k[3]) end
local SH = INV + 256
if os.getenv('VS_DEST') then            -- first go to another room, see scene_jump.lua
    local z1, m1, raw = os.getenv('VS_DEST'):match('^(%d+):(%d+):(.*)$'); local k, p = 1, u32(ROOM + 112); local off = { 0, 1, 5, 6, 7 }
    for v in raw:gmatch('%d+') do w8(p + off[k], tonumber(v)); k = k + 1 end; w8(p + 4, 0)
    local d = doors()[1]; goto_tile(d.x, d.z, function() pin() end); for _ = 1, 900 do run(1); local z, m = where(); if z == tonumber(z1) and m == tonumber(m1) then break end end; settle(); run(200)
end
local hits = {}
if mode == 'shield' then
    for i = 0, 47 do w8(SH + i, 0) end; w8(SH, 1); for i, v in ipairs({ 128, 2, 102, 1 }) do w8(SH + 3 + i, v) end; w16(SH + 8, 5000); w16(SH + 10, 50); w16(SH + 12, 4000); w16(SH + 14, 20); w8(SH + 17, 5); w16(SH + 40, 1); w8(SH + 43, 1)
    press('TRIANGLE', 80); press('CIRCLE', 90); press('CIRCLE', 80); press('DOWN', 20); press('CIRCLE', 80); press('DOWN', 20); shot('list'); press('CIRCLE', 150)
    for _ = 1, 8 do if u8(0x800F196C) == 1 then break end; press('CROSS', 60) end
end
if mode ~= 'sheathed' and mode ~= 'shield' and u32(me().ptr + 32) == 0 then press('CIRCLE', 60) end
local function shield() local s = me().st + 468; return u8(s + 0xDA) end
say(mode, 'shield slot', shield(), info()); shot('start')
local h0, n0 = heap(); local done, refused, slow, wrong, low = 0, 0, 0, 0, h0; local dp = {}
for i = 1, 8 do dp[i] = u16(INV + BL + 44 * (i - 1) + 8) end; dp[1] = 12000; w16(me().st + 60 + 0x114, 12000)
local hadshield = shield()
for i = 1, N do
    local W = me().st + 60; local from = u8(W + 0x10D); local taps = mode == 'fight' and tonumber(os.getenv('VS_TAPS') or '1') or math.random(1, 7); local want = (from - 1 + taps) % 8 + 1
    if i % 3 == 0 then dp[from] = dp[from] - 7; w16(W + 0x114, dp[from]) end                      -- wear that must survive the swap
    local n = ring(taps); if n > slow and n <= 600 then slow = n end; W = me().st + 60
    if u8(W + 0x10D) == want then
        done = done + 1; local class = want == 1 and 2 or K[want - 1][1]; local two = class == 8 or class >= 3 and class % 2 == 1
        local eq = 0; for s = 0, 7 do eq = eq + u8(INV + WE + 32 * s + 3) end
        if u8(me().ptr + 37) ~= class or u16(W + 0x114) ~= dp[want] or eq ~= 1 or u32(u32(0x800F4588)) == 0 or (hadshield ~= 0 and (shield() == 0) ~= two) then wrong = wrong + 1; if wrong < 4 then say('WRONG', i, 'want', want, info(), 'dp', dp[want], 'eq', eq, 'shield', shield()) end end
    else refused = refused + 1 end
    if mode == 'fight' then for try = 1, 3 do local c0 = u8(me().ptr + 37); if (hits[c0] or 0) > 0 then break end
        if u32(me().ptr + 32) == 0 then press('CIRCLE', 70) end
        for _ = 1, 200 do local m, e = me(), enemies()[1]; if (e.px - m.px) ^ 2 + (e.pz - m.pz) ^ 2 < 140 * 140 then break end; steer(e.px - m.px, e.pz - m.pz); run(2) end
        hold(); run(2); hold('CIRCLE'); run(4); hold(); run(44); hold('CIRCLE'); run(4); hold(); local c = u8(me().ptr + 37)
        for _ = 1, 130 do wait(); local e = enemies()[1]; if e and e.hp < 999 then hits[c] = (hits[c] or 0) + 1; if hits[c] == 1 then shot('hit') end end; pin() end end; if u8(me().st + 60 + 0x10D) == want then dp[want] = u16(me().st + 60 + 0x114) end
        if u8(me().st + 60 + 0x10D) ~= want then dp[u8(me().st + 60 + 0x10D)] = u16(me().st + 60 + 0x114); end
    end
    if mode == 'fight' then say('swap', i, 'to', want, info(), 'enemy', #enemies()) end
    local h = heap(); if h < low then low = h end; run(mode == 'enemy' and 30 or 6)
    if i % 20 == 0 then shot('s') end
end
for _ = 1, 9 do if u8(me().st + 60 + 0x10D) == 1 then break end; ring((9 - u8(me().st + 60 + 0x10D)) % 8) end
run(20); local h1, n1 = heap(); say(mode, 'swaps', done, 'refused', refused, 'wrong', wrong, 'longest', slow, 'frames | heap free', h0, '->', h1, 'lowest', low, 'pieces', n0, '->', n1, '| room', table.concat({ where() }, '/'), '| end', info(), 'shield', shield()); shot('end')

if mode == 'fight' then local t = {}; for c = 1, 9 do t[c] = 'class' .. c .. ':' .. (hits[c] or 0) end; say('hits landed', table.concat(t, ' ')) end
