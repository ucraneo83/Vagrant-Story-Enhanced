-- Two real chains on the first Bat; compares damage dealt with weapon DP lost and PP gained.
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local D, SET, LEN = 0x800F19CC, 0x80060020, tonumber(os.getenv('VS_CHAIN') or '9')
for _, id in ipairs({ 22, 24 }) do local a = 0x8004B9DC + 52 * id + 13; w8(a, bit32or(u8(a), 0x80)) end
w8(SET + 12, 22); w8(SET + 13, 24)
local dealt, hits = 0, 0
local function run(n) for _ = 1, n do wait(); for _, a in ipairs(actors()) do if a.st ~= 0 then
    if a.slot ~= 0 and u16(a.st + 26) == 999 and a.hp < 999 then dealt = dealt + 999 - a.hp; hits = hits + 1 end
    w16(a.st + 26, 999); w16(a.st + 24, 999); for i = 0, 5 do local l = a.st + 920 + 220 * i; if u16(l + 2) ~= 0 then w16(l + 2, 500); w16(l, 500) end end end end end end
local function d() local m, e = me(), enemies()[1]; return math.sqrt((e.px - m.px) ^ 2 + (e.pz - m.pz) ^ 2) end
run(2); if u32(me().ptr + 32) == 0 then hold('CIRCLE'); run(4); hold(); run(60) end
local W = me().st + 60; local dp0, pp0 = u16(W + 0x114), u16(W + 0x110)
for try = 1, 4 do
    for _ = 1, 400 do if d() < 150 then break end; local m, e = me(), enemies()[1]; steer(e.px - m.px, e.pz - m.pz); run(2) end
    hold(); run(2); hold('CIRCLE'); run(4); hold(); run(42); hold('CIRCLE'); run(4); hold(); local btn, idle, h0 = 1, 0, hits
    for f = 1, 1500 do
        local p = u32(D); local n, win, tm, tried = u8(p + 4), u16(p + 11274), u16(p + 11272), u8(p + 11270)
        if win ~= 0 and tm >= win + 2 and tm <= win + 3 and tried == 0 and n < LEN then btn = btn == 1 and 2 or 1; hold(btn == 1 and 'CIRCLE' or 'TRIANGLE'); run(3); hold(); idle = 0 else run(1); idle = idle + 1 end
        if idle > 130 then break end
    end
    say('try', try, 'hits', hits, 'damage dealt', dealt, 'DP lost', dp0 - u16(W + 0x114), 'PP', pp0, '->', u16(W + 0x110), 'max', u16(W + 0x112))
    if hits >= LEN then break end
end
