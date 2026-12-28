-- After a finished preview, leave without combining and look at screens that must stay as in the original (no difference column, white totals).
run(5); for k, v in ipairs({ { 2, 1, 20, 4 }, { 3, 3, 25, 3 } }) do give(v[1], v[2], v[3], 1); local n = v[1] - 1; local b = INV + BL + 44 * n; w8(b + 42, 0); w16(b + 40, v[4]); for i = 0, 6 do w8(b + 24 + i, i * 7 * k) end
    for i = 0, 31 do w8(INV + WE + 32 * n + i, 0) end; w16(INV + GR + 16 * n + 12, 0) end
w8(u32(0x800F1C84) + 48, 6)
local function mark() return u16(0x801024C0 + 126) == 0x5E11 and 'MARKED' or 'clean' end
press('TRIANGLE', 80); press('CIRCLE', 90); press('DOWN', 14); press('CIRCLE', 100); for _ = 1, 5 do press('DOWN', 14) end; press('CIRCLE', 100); press('CIRCLE', 200)
press('CIRCLE', 100); press('DOWN', 14); press('DOWN', 14); press('CIRCLE', 120); press('CIRCLE', 100); press('DOWN', 14); press('DOWN', 14); press('CIRCLE', 120); shot('preview'); say('preview', mark())
press('CROSS', 60); press('CROSS', 60); press('CROSS', 120); shot('left'); press('CROSS', 120); shot('setup')
for _ = 1, 5 do press('UP', 14) end; press('CIRCLE', 200); shot('assemble'); press('CIRCLE', 100); press('DOWN', 14); press('DOWN', 14); shot('bladelist'); say('assemble, blade list', mark())
press('CROSS', 100); press('CROSS', 100); press('CROSS', 100); press('CROSS', 100); shot('menu'); say('end', mark())
