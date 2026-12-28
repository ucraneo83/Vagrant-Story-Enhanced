-- First chain press good, second one well timed with VS_B2 (CIRCLE = the same button again, TRIANGLE = the other); films the screen after it.
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local D, SET = 0x800F19CC, 0x80060020
for _, id in ipairs({ 22, 24 }) do local a = 0x8004B9DC + 52 * id + 13; w8(a, bit32or(u8(a), 0x80)) end
w8(SET + 12, 22); w8(SET + 13, 24)
local function run(n) for _ = 1, n do wait(); for _, a in ipairs(actors()) do if a.st ~= 0 then w16(a.st + 26, 999); w16(a.st + 24, 999); for i = 0, 5 do local l = a.st + 920 + 220 * i; if u16(l + 2) ~= 0 then w16(l + 2, 500); w16(l, 500) end end end end end end
local function d() local m, e = me(), enemies()[1]; return math.sqrt((e.px - m.px) ^ 2 + (e.pz - m.pz) ^ 2) end
run(2); if u32(me().ptr + 32) == 0 then hold('CIRCLE'); run(4); hold(); run(60) end
for _ = 1, 400 do if d() < 150 then break end; local m, e = me(), enemies()[1]; steer(e.px - m.px, e.pz - m.pz); run(2) end
hold(); run(2); hold('CIRCLE'); run(4); hold(); run(42); hold('CIRCLE'); run(4); hold()
local n, armed = 0, true
for f = 1, 900 do local p = u32(D); local win, tm, tried = u16(p + 11274), u16(p + 11272), u8(p + 11270)
    if win == 0 or tm < win then armed = true end
    if armed and win ~= 0 and tm >= win + 2 and tried == 0 then
        n = n + 1; armed = false; local b = n == 1 and 'CIRCLE' or (os.getenv('VS_B2') or 'CIRCLE')
        hold(b); run(2); hold(); p = u32(D); say('press', n, b, 'links before', u32(p), 'success', u8(p + 11269), 'attempted', u8(p + 11270))
        if n == 1 then for k = 1, 2 do run(6); shot('first' .. k) end else for k = 1, 5 do run(6); shot('second' .. k) end; return end
    end
    run(1) end
say('no second press', n)
