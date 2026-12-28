-- Same for VS_SLOT 1 shield, 2 right arm, 5 body, 7 accessory, with a second item made from the worn one. Loaded by scene_switch.lua.
local ffi = require('ffi'); run(5); local AR, SH, slot = INV + 1600, INV + 256, tonumber(os.getenv('VS_SLOT'))
local function armor(to, from) copy(AR + 40 * (to - 1), AR + 40 * (from - 1), 40); local a = AR + 40 * (to - 1); w8(a + 38, 0); w8(a + 39, to)
    w8(a + 13, u8(a + 13) + 6); w8(a + 14, (u8(a + 14) - 3) % 256); w8(a + 15, (u8(a + 15) - 1) % 256)
    for i = 0, 7 do w8(a + 20 + i, (i * 3 - 6) % 256); w8(a + 28 + i, (9 - i * 4) % 256) end end
local worn = {}; for i = 1, 16 do local a = AR + 40 * (i - 1); if u8(a + 38) ~= 0 then worn[u8(a + 38)] = i end; if u8(a) ~= 0 then say('armor slot', i, 'id', u8(a), 'cat', u8(a + 3), 'limb', u8(a + 38)) end end
if slot == 1 then
    for k = 0, 1 do local s = SH + 48 * k; for i = 0, 47 do w8(s + i, 0) end; w8(s, k + 1); for i, v in ipairs({ 128, 2, 102, 1 }) do w8(s + 3 + i, v) end; w16(s + 8, 5000); w16(s + 10, 50); w16(s + 12, 4000); w16(s + 14, 20); w8(s + 17, 5 + 4 * k); w8(s + 18, (3 - 5 * k) % 256); for i = 0, 7 do w8(s + 24 + i, (i + 5 * k) % 256); w8(s + 32 + i, (4 - 7 * k * (i % 2)) % 256) end; w16(s + 40, 1); w8(s + 43, k + 1) end
else armor(9, worn[slot == 7 and 6 or slot - 1] or worn[slot] or 1); if slot == 7 then for i = 1, 16 do if u8(AR + 40 * (i - 1) + 3) == 7 and i ~= 9 then armor(9, i) end end end end
press('TRIANGLE', 80); press('CIRCLE', 90); press('CIRCLE', 80); for _ = 1, slot do press('DOWN', 14) end; shot('slots')
press('CIRCLE', 80); shot('first')
if slot == 1 then press('DOWN', 20); press('CIRCLE', 200); press('CIRCLE', 80); shot('worn') end     -- put the first shield on, open the list again
press('DOWN', 30); shot('other'); press('DOWN', 30); shot('other2'); press('SQUARE', 40); shot('page2')
