-- Presses VS_OFF_T timer units from the target moment (negative = early) in a chain on the first Bat and films the screen after it.
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local D, SET, OFFS = 0x800F19CC, 0x80060020, tonumber(os.getenv('VS_OFF_T'))
for _, id in ipairs({ 22, 24 }) do local a = 0x8004B9DC + 52 * id + 13; w8(a, bit32or(u8(a), 0x80)) end
w8(SET + 12, 22); w8(SET + 13, 24)
local function run(n) for _ = 1, n do wait(); for _, a in ipairs(actors()) do if a.st ~= 0 then w16(a.st + 26, 999); w16(a.st + 24, 999); for i = 0, 5 do local l = a.st + 920 + 220 * i; if u16(l + 2) ~= 0 then w16(l + 2, 500); w16(l, 500) end end end end end end
local function d() local m, e = me(), enemies()[1]; return math.sqrt((e.px - m.px) ^ 2 + (e.pz - m.pz) ^ 2) end
run(2); if u32(me().ptr + 32) == 0 then hold('CIRCLE'); run(4); hold(); run(60) end
for _ = 1, 400 do if d() < 150 then break end; local m, e = me(), enemies()[1]; steer(e.px - m.px, e.pz - m.pz); run(2) end
hold(); run(2); hold('CIRCLE'); run(4); hold(); run(42); hold('CIRCLE'); run(4); hold()
local win0
for f = 1, 900 do local p = u32(D); local win, tm, tried = u16(p + 11274), u16(p + 11272), u8(p + 11270)
    if win ~= 0 and tm < win and OFFS >= 0 then win0 = win end
    if tried == 0 and ((OFFS < 0 and win ~= 0 and tm >= win + OFFS) or (OFFS >= 0 and win ~= 0 and tm >= win + OFFS)) or (OFFS <= -90 and win == 0 and tm >= 6 and tried == 0 and tm < 60) then
        say('press at', tm, 'target', win); hold('TRIANGLE'); run(2); hold(); p = u32(D); say('success', u8(p + 11269), 'attempted', u8(p + 11270))
        for k = 1, 6 do shot('after' .. k); run(6) end; return
    end
    run(1) end
say('no press')
