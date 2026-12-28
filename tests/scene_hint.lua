-- Opens the targeting screen on the first Bat with chosen resistances and takes pictures. Also checks that nothing leaks into its stats.
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local ffi = require('ffi'); local mem = PCSX.getMemPtr()
local function grab(a, n) return ffi.string(mem + tonumber(a) % 0x200000, n) end
local function pin() for _, a in ipairs(actors()) do if a.st ~= 0 then w16(a.st + 26, 999); w16(a.st + 24, 999) end end end
local function run(n) for _ = 1, n do wait(); pin() end end
local function press(b, k) hold(b); run(4); hold(); run(k) end
run(2); if u32(me().ptr + 32) == 0 then press('CIRCLE', 60) end
local e0 = enemies()[1]; local o = {}; for i = 0, 3 do o[i] = u16(e0.st + 928 + 2 * i) end; for i = 0, 6 do o[10 + i] = u16(e0.st + 936 + 2 * i) end
local dp = u16(me().st + 60 + 0x114)
for _, t in ipairs({ { 'normal' }, { 'phy60', aff = 60 }, { 'edged60', ty = 60 }, { 'immune', aff = 100 }, { 'tough', str = 170 }, { 'worn', worn = 1 } }) do if not os.getenv('VS_CASE') or os.getenv('VS_CASE') == t[1] then for try = 1, 6 do
    for _ = 1, 300 do local m, e = me(), enemies()[1]; if (e.px - m.px) ^ 2 + (e.pz - m.pz) ^ 2 < 150 * 150 then break end; steer(e.px - m.px, e.pz - m.pz); run(2) end
    hold(); run(2); local e = enemies()[1]
    for i = 0, 3 do w16(e.st + 928 + 2 * i, o[i]) end; for i = 0, 6 do w16(e.st + 936 + 2 * i, o[10 + i]) end; w16(e.st + 34, 96); w16(me().st + 60 + 0x114, dp)
    if t.aff then w16(e.st + 936, t.aff) end; if t.ty then w16(e.st + 928 + 4, t.ty) end; if t.str then w16(e.st + 34, t.str) end; if t.worn then w16(me().st + 60 + 0x114, 0); w16(e.st + 34, 118); for i = 0, 6 do w16(e.st + 936 + 2 * i, 0) end end
    local s0, w0 = grab(e.st + 920, 1320), grab(me().st + 60, 0x198)
    hold('CIRCLE'); run(4); hold(); run(70); local open = u8(0x800F196C) == 2; if open then shot(t[1]) end
    if open then say(t[1], 'stats untouched', grab(e.st + 924, 1316) == s0:sub(5) and grab(me().st + 60, 0x198) == w0) end; press('CROSS', 60); if open then break end end end
end
