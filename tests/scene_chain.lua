-- Real chains on the first Bat with perfect timing. Heavy Shot (22) and Mind Assault (24) are unlocked and mapped by the harness.
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local LEN, D, SET = tonumber(os.getenv('VS_CHAIN') or '16'), 0x800F19CC, 0x80060020
for _, id in ipairs({ 22, 24 }) do local a = 0x8004B9DC + 52 * id + 13; w8(a, bit32or(u8(a), 0x80)) end
w8(SET + 12, 22); w8(SET + 13, 24)
local function pin() for _, a in ipairs(actors()) do if a.st ~= 0 then w16(a.st + 26, 999); w16(a.st + 24, 999); for i = 0, 5 do local l = a.st + 920 + 220 * i; if u16(l + 2) ~= 0 then w16(l + 2, 500); w16(l, 500) end end end end end
local function risk() return u16(me().st + 32) end
local function run(n) for _ = 1, n do wait(); pin() end end
local function d() local m, e = me(), enemies()[1]; return math.sqrt((e.px - m.px) ^ 2 + (e.pz - m.pz) ^ 2) end
run(2); if u32(me().ptr + 32) == 0 then hold('CIRCLE'); run(4); hold(); run(60) end
local best = 0
for try = 1, 6 do
    for _ = 1, 400 do if d() < 150 then break end; local m, e = me(), enemies()[1]; steer(e.px - m.px, e.pz - m.pz); run(2) end
    hold(); run(2); hold('CIRCLE'); run(4); hold(); run(42); local r0 = risk(); hold('CIRCLE'); run(4); hold()
    local seen, last, btn, log, idle = 0, r0, 1, {}, 0
    for f = 1, 1500 do
        local p = u32(D); local n, win, tm, tried = u8(p + 4), u16(p + 11274), u16(p + 11272), u8(p + 11270)
        if n ~= seen or risk() ~= last then
            if n > 0 then log[#log + 1] = n .. ':' .. risk() end
            seen, last, idle = n, risk(), 0
        end
        if win ~= 0 and tm >= win + 2 and tm <= win + 3 and tried == 0 and n < LEN then
            btn = btn == 1 and 2 or 1; hold(btn == 1 and 'CIRCLE' or 'TRIANGLE'); run(3); hold()
            if n == 5 and best < 5 then shot('chain') end
        else run(1) end
        idle = idle + 1; if idle > 130 then break end
    end
    say('try', try, 'start RISK', r0, 'hit:RISK', table.concat(log, ' ')); best = math.max(best, #log)
    if best >= LEN then break end
end
say('longest', best); shot('end')
