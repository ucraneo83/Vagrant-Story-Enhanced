-- Stays in the targeting sphere next to the soldiers and presses everything there, with random stats so that every hint appears. Watches for a freeze.
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'); math.randomseed(tonumber(os.getenv('VS_SEED') or '1')); local FB, still, last, trail, n, aims = 0x8005E210, 0, -1, {}, 0, 0
local BUF = 0x8005DFF0; if os.getenv('VS_ANALOG') then w32(0x8002B95C, 0x03E00008); w32(0x8002B960, 0x24020007); PCSX.invalidateCache() end
local st = { 128, 128, 128, 128 }; if os.getenv('VS_ANALOG') then _G.STICK = PCSX.Events.createEventListener('GPU::Vsync', function() for i = 1, 4 do w8(BUF + 3 + i, st[i]) end end) end
local function note(s) trail[#trail + 1] = FRAME .. ':' .. s; if #trail > 16 then table.remove(trail, 1) end end
_G.PAUSE = PCSX.Events.createEventListener('ExecutionFlow::Pause', function() print('@ STOPPED ' .. table.concat(trail, ' ')); pcall(function() local g = PCSX.getRegisters(); print(string.format('@ regs pc %08X ra %08X sp %08X', tonumber(g.pc), tonumber(g.GPR.n.ra), tonumber(g.GPR.n.sp))) end); io.stdout:flush() end)
local function run(k) for _ = 1, k do wait(); local b = u32(FB); if b == last then still = still + 1 else still = 0 end; last = b
    if still == 300 and u8(0x800F51C0) ~= 7 then say('FROZEN exec', u8(0x800F196C), 'camera', u32(0x800F18F0), table.concat(trail, ' ')); pcall(function() local g = PCSX.getRegisters(); say(string.format('pc %08X ra %08X sp %08X', tonumber(g.pc), tonumber(g.GPR.n.ra), tonumber(g.GPR.n.sp))) end); shot('frozen'); ram('frozen.bin'); PCSX.quit(7); wait(60) end
    for _, a in ipairs(actors()) do if a.st ~= 0 and a.hp > 0 and a.hp < 140 then w16(a.st + 24, 240) end end end end
local function press(b, k) note(b); hold(b); run(math.random(2, 5)); hold(); run(k) end
local KEYS = { 'UP', 'DOWN', 'UP', 'DOWN', 'LEFT', 'RIGHT', 'L1', 'R1', 'L2', 'R2', 'START', 'SELECT', 'SQUARE', 'TRIANGLE', 'R3', 'L3' }
run(5); local texts = {}
for round = 1, 400 do
    local m = me(); local es = enemies(); if #es == 0 then break end; table.sort(es, function(p, q) return (p.px - m.px) ^ 2 + (p.pz - m.pz) ^ 2 < (q.px - m.px) ^ 2 + (q.pz - m.pz) ^ 2 end); local e = es[1]
    if (e.px - m.px) ^ 2 + (e.pz - m.pz) ^ 2 > 200 ^ 2 and u8(0x800F196C) < 2 then local f0 = FRAME; goto_tile(e.x, e.z, function() local q = me(); for _, w in ipairs(enemies()) do if (w.px - q.px) ^ 2 + (w.pz - q.pz) ^ 2 < 180 ^ 2 then return 'near' end end; if FRAME - f0 > 200 then return 'late' end end); hold(); run(3) end
    for _, w in ipairs(es) do w16(w.st + 34, math.random(3) == 1 and math.random(90, 220) or 91); for l = 0, 5 do local p = w.st + 920 + 220 * l; for i = 1, 3 do w16(p + 8 + 2 * i, math.random(4) == 1 and math.random(0, 110) or 5) end; w16(p + 16, math.random(4) == 1 and math.random(0, 110) or 10) end end
    w16(me().st + 60 + 0x114, math.random(4) == 1 and 0 or math.random(0, 12600)); w16(me().st + 32, math.random(5) == 1 and 99 or 0)
    press('CIRCLE', 30)
    if u8(0x800F196C) == 2 then aims = aims + 1; for _ = 1, math.random(3, 14) do
        if os.getenv('VS_ANALOG') and math.random(3) == 1 then st[1], st[2] = ({ 0, 255, 128 })[math.random(3)], ({ 0, 255, 128 })[math.random(3)]; note('stick' .. st[1] .. ',' .. st[2]); run(math.random(3, 30)); st[1], st[2] = 128, 128; run(3) else press(KEYS[math.random(#KEYS)], math.random(0, 12)) end; n = n + 1 end
        press(({ 'CIRCLE', 'CROSS', 'CIRCLE' })[math.random(3)], 50) end
    if me().hp <= 0 or u8(0x800F51C0) == 7 then say('Ashley died, end of this run: rounds', round, 'aims', aims, 'presses', n); break end
    local stuck = 0; for t = 1, 25 do if u8(0x800F196C) < 2 then break end; stuck = t; press(t % 3 == 0 and 'CIRCLE' or 'CROSS', 40) end
    if stuck >= 25 and u8(0x800F51C0) ~= 7 then say('STUCK exec', u8(0x800F196C), 'camera', u32(0x800F18F0), 'enemies', #enemies(), 'menu', u8(0x800F51C0), table.concat(trail, ' ')); shot('stuck'); ram('stuck.bin'); break end
    if round % 10 == 0 then say('rounds', round, 'aims', aims, 'presses', n) end
end
