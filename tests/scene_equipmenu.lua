-- Opens the equip list for VS_SLOT (0 weapon, 1 shield, 2.. armor) with a second, different item and moves over it. Loaded by scene_switch.lua.
run(5); give(2, tonumber(os.getenv('VS_KCLASS') or '3'), tonumber(os.getenv('VS_KID') or '25'), tonumber(os.getenv('VS_KMODEL') or '28'))
local b = INV + BL + 44; w8(b + 12, 22); w8(b + 13, 0xFE); w8(b + 14, 0xFA); w8(b + 15, 3)       -- blade 2: STR 22, INT -2, AGL -6, RISK 3
for i, v in ipairs({ 9, -3, 4, 0, -7, 12 }) do w8(b + 24 + i - 1, v % 256) end                       -- class
for i, v in ipairs({ 2, 14, -5, 0, 3, -8, 6 }) do w8(b + 32 + i - 1, v % 256) end                   -- affinity
w16(b + 4, 18000); w16(b + 6, 90); w16(b + 8, 9000); w16(b + 10, 45)
press('TRIANGLE', 80); press('CIRCLE', 90); press('CIRCLE', 80)
for _ = 1, tonumber(os.getenv('VS_SLOT') or '0') do press('DOWN', 14) end
press('CIRCLE', 80); shot('current'); press('DOWN', 30); press('DOWN', 30); shot('other'); press('SQUARE', 40); shot('page2'); press('SQUARE', 40); shot('page3'); press('SQUARE', 40); shot('page4'); press('UP', 40); shot('back')
