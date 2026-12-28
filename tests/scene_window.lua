-- Presses one step at a time later than the target moment and reports the latest one the game accepts, per chain link.
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local D, SET, LATE = 0x800F19CC, 0x80060020, tonumber(os.getenv('VS_LATE'))
for _, id in ipairs({ 22, 24 }) do local a = 0x8004B9DC + 52 * id + 13; w8(a, bit32or(u8(a), 0x80)) end
w8(SET + 12, 22); w8(SET + 13, 24)
local function run(n) for _ = 1, n do wait(); for _, a in ipairs(actors()) do if a.st ~= 0 then w16(a.st + 26, 999); w16(a.st + 24, 999); for i = 0, 5 do local l = a.st + 920 + 220 * i; if u16(l + 2) ~= 0 then w16(l + 2, 500); w16(l, 500) end end end end end end
local function d() local m, e = me(), enemies()[1]; return math.sqrt((e.px - m.px) ^ 2 + (e.pz - m.pz) ^ 2) end
run(2); if u32(me().ptr + 32) == 0 then hold('CIRCLE'); run(4); hold(); run(60) end
for _ = 1, 400 do if d() < 150 then break end; local m, e = me(), enemies()[1]; steer(e.px - m.px, e.pz - m.pz); run(2) end
hold(); run(2); hold('CIRCLE'); run(4); hold(); run(42); hold('CIRCLE'); run(4); hold()
local links, btn, idle, r, pressed = 0, 1, 0, {}, false
for f = 1, 1500 do
    local p = u32(D); local win, tm, tried = u16(p + 11274), u16(p + 11272), u8(p + 11270)
    if win == 0 or tm < win then pressed = false end
    if win ~= 0 and tm >= win + LATE and tried == 0 and not pressed then      -- LATE is in timer units (2 per 1/30 s)
        btn = btn == 1 and 2 or 1; hold(btn == 1 and 'CIRCLE' or 'TRIANGLE'); run(2); hold(); pressed = true
        run(1); local ok = u8(u32(D) + 11269); r[#r + 1] = links .. (ok == 1 and ':ok' or ':no'); if ok ~= 1 then break end; links = links + 1; idle = 0
        if links >= 9 then break end
    else run(1); idle = idle + 1; if idle > 200 then break end end
end
say('late by', LATE, 'links made', links, '|', table.concat(r, ' '))
