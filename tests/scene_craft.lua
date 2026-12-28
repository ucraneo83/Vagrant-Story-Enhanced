-- Workshop: COMBINE for VS_SLOT 0 blades, 1 shields, 2 armor. VS_REV=1 fills the second place first. Checks that the numbers shown in the list
-- are the ones of the final preview and, after confirming, of the item made. Loaded by scene_switch.lua.
run(5); local slot, rev = tonumber(os.getenv('VS_SLOT')), os.getenv('VS_REV') == '1'
local SH, AR, ST, SIA = INV + 256, INV + 1600, 0x801024C0, 0x801024A8
local function s8(a) local v = u8(a); return v > 127 and v - 256 or v end
local function s16(a) local v = u16(a); return v > 32767 and v - 65536 or v end
local function shown() local t = {}; for _, r in ipairs({ { 0, 5 }, { 16, 22 }, { 32, 34 } }) do for i = r[1], r[2] do if not (slot == 0 and i >= 32) then t[#t + 1] = s16(ST + 2 * i) end end end; for i = 0, 2 do t[#t + 1] = s16(SIA + 2 * i) end; return table.concat(t, ',') end
local function made(a, c, f, t, s) local r = {}; for i = 0, 5 do r[#r + 1] = s8(a + c + i) end; for i = 0, 6 do r[#r + 1] = s8(a + f + i) end; if t then for i = 0, 2 do r[#r + 1] = s8(a + t + i) end end; for i = 0, 2 do r[#r + 1] = s8(a + s + i) end; return table.concat(r, ',') end
local base, size, at
if slot == 0 then
    base, size, at = INV + BL, 44, function(a) return made(a, 24, 32, nil, 12) end
    for k, v in ipairs({ { 2, 1, 20, 4 }, { 3, 3, 25, 3 }, { 4, 6, 50, 5 } }) do give(v[1], v[2], v[3], 1); local b = INV + BL + 44 * (v[1] - 1); w8(b + 42, 0); w16(b + 40, v[4])
        for i = 0, 6 do w8(b + 24 + i, (i * 7 * k - 9) % 256); w8(b + 32 + i, (20 - i * 5 * k) % 256) end; w16(b + 4, 9000 + 2000 * k); w8(b + 12, 8 + k)
        for i = 0, 31 do w8(INV + WE + 32 * (v[1] - 1) + i, 0) end; for i = 0, 15 do w8(INV + GR + 16 * (v[1] - 1) + i, 0) end end
elseif slot == 1 then
    base, size, at = SH + 4, 48, function(a) return made(a, 20, 28, 16, 13) end
    for k = 0, 2 do local s = SH + 48 * k; for i = 0, 47 do w8(s + i, 0) end; w8(s, k + 1); w8(s + 4, 127 + 3 * k); w8(s + 5, 1 + 3 * k); w8(s + 6, 102 + k); w8(s + 7, 1); w16(s + 8, 5000); w16(s + 10, 50); w16(s + 12, 4000); w16(s + 14, 20); w8(s + 17, 5 + 4 * k); w8(s + 18, (3 - 5 * k) % 256)
        for i = 0, 7 do w8(s + 24 + i, (i + 5 * k) % 256); w8(s + 32 + i, (4 - 7 * k * (i % 2)) % 256) end; w8(s + 20, 3 * k); w16(s + 40, 3 + k); w8(s + 43, k + 1) end
else
    base, size, at = AR, 40, function(a) return made(a, 20, 28, 16, 13) end
    for k, from in ipairs({ 3, 4, 5 }) do local a = AR + 40 * (6 + k); copy(a, AR + 40 * (from - 1), 40); w8(a + 38, 0); w8(a + 39, 7 + k); w16(a + 36, 2 + k)
        for i = 0, 7 do w8(a + 20 + i, (i * 3 * k - 6) % 256); w8(a + 28 + i, (9 - i * 4 * k) % 256) end end
end
w8(u32(0x800F1C84) + 48, 6)      -- a workshop for every metal
press('TRIANGLE', 80); press('CIRCLE', 90); press('DOWN', 14); press('CIRCLE', 100); shot('setup')
for _ = 1, 5 do press('DOWN', 14) end; press('CIRCLE', 100); for _ = 1, slot do press('DOWN', 14) end; shot('combine'); press('CIRCLE', 200); shot('empty')
local avail, pairat = 0x8010BCA4, ({ [0] = 0x8010BD10, 0x8010BD44, 0x8010BD7C })[slot]
local function choose(id) for _ = 1, 20 do local h = u8(avail + u32(0x8010BC9C) + u8(0x8010BCA2)); if h == id then return true end; press('DOWN', 14) end; say('ERROR: item not in the list', id) end
local a, b = slot == 0 and 2 or slot == 1 and 1 or 8, slot == 0 and 3 or slot == 1 and 2 or 9
if rev then press('DOWN', 14) end
press('CIRCLE', 100); choose(a); shot('first'); press('CIRCLE', 120)
if rev then run(1) end; run(20); shot('one'); say('pair', u8(pairat), u8(pairat + 1))
press('CIRCLE', 100); choose(b); run(30); shot('second'); local list = shown(); press('SQUARE', 40); shot('page2'); press('SQUARE', 40)
hold('L1'); run(30); shot('own'); say('own numbers with L1', shown() == at(base + size * (b - 1)) and 'ok' or 'ERROR ' .. shown() .. ' / ' .. at(base + size * (b - 1))); hold(); run(20)
say('back to the result', shown() == list and 'ok' or 'ERROR'); choose(b + 1); run(20); shot('third'); press('UP', 20); press('UP', 20); choose(b)
press('CIRCLE', 120); say('pair', u8(pairat), u8(pairat + 1)); local cur = ({ [0] = 0x8010BC63, 0x8010BC6F, 0x8010BC7B })[slot]; for _ = 1, 6 do if u8(cur) == 3 then break end; press('DOWN', 14) end; run(10); say('cursor on OK', u8(cur) == 3 and 'ok' or 'ERROR ' .. u8(cur))
shot('final'); say('list = final preview', shown() == list and 'ok' or 'ERROR ' .. list .. ' / ' .. shown())
press('START', 90); shot('confirm'); press('CIRCLE', 200); shot('done')
local id = rev and b or a; say('list = item made', at(base + size * (id - 1)) == list and 'ok' or 'ERROR ' .. list .. ' / ' .. at(base + size * (id - 1)), 'id', u8(base + size * (id - 1)))
