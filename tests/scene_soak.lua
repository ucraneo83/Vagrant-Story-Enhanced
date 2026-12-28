-- Fights like a player in room VS_DEST with random choices (seed VS_SEED) and watches for a freeze: the picture buffer must keep flipping.
local bit = require('bit'); dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'); math.randomseed(tonumber(os.getenv('VS_SEED') or '1'))
local FB, still, last, fights, kills, shots = tonumber(os.getenv('VS_FB')), 0, -1, 0, 0, 0; local HINTS, trail = {}, {}
local function note(s) trail[#trail + 1] = FRAME .. ':' .. s; if #trail > 14 then table.remove(trail, 1) end end
local function regs() pcall(function() local g = PCSX.getRegisters(); say('FROZEN pc', string.format('%08X ra %08X sp %08X', tonumber(g.pc), tonumber(g.GPR.n.ra), tonumber(g.GPR.n.sp))) end) end
_G.PAUSE = PCSX.Events.createEventListener('ExecutionFlow::Pause', function() print('@ EXCEPTION ' .. table.concat(trail, ' ')); io.stdout:flush() end)
local function run(n) for _ = 1, n do wait(); local b = u32(FB); if b == last then still = still + 1 else still = 0 end; last = b
    if still == 400 then regs(); say('FROZEN mode', u8(0x800F196C), 'camera', u32(0x800F18F0), 'trail', table.concat(trail, ' ')); shot('frozen'); local ok = pcall(ram, 'frozen.bin'); PCSX.quit(7); wait(30) end
    local a = me(); if a and a.st ~= 0 and a.hp > 0 and a.hp < 120 then w16(a.st + 24, 250) end; if os.getenv('VS_PIN') then for _, e in ipairs(actors()) do if e.slot ~= 0 and e.st ~= 0 and e.hp > 0 and e.hp < 60 then w16(e.st + 24, 150) end end end end end
local function press(b, k) note(b); hold(b); run(4); hold(); run(k) end
run(5); if os.getenv('VS_DEST') then local z1, m1, raw = os.getenv('VS_DEST'):match('^(%d+):(%d+):(.*)$'); local k, p = 1, u32(ROOM + 112); local off = { 0, 1, 5, 6, 7 }
    for v in raw:gmatch('%d+') do w8(p + off[k], tonumber(v)); k = k + 1 end; w8(p + 4, 0); local d = doors()[1]; goto_tile(d.x, d.z); for _ = 1, 900 do run(1); local z, m = where(); if z == tonumber(z1) and m == tonumber(m1) then break end end; settle(); run(120) end
local function talk(n) for _ = 1, n do local a = me(); if u8(0x800F196C) ~= 3 and a and a.ent ~= 0 then return end; press('CIRCLE', 14) end end
for to in (os.getenv('VS_ROUTE') or ''):gmatch('%d+') do to = tonumber(to)            -- through the real doors, talking through the scenes
    for try = 1, 8 do local z, m = where(); if m == to then break end; for _, d in ipairs(doors()) do if d.mpd == to then local f0 = FRAME; local r = goto_tile(d.x, d.z, function() if FRAME - f0 > 900 then return 'late' end; if u8(0x800F196C) == 3 then return 'scene' end end); say('to', to, r); if r == 'scene' then shot('scene'); talk(60) end; run(60) end end end
    for _ = 1, 600 do run(1); local a = me(); if a and a.ent ~= 0 and u8(TRANS) == 0 then break end end; run(60); say('arrived', table.concat({ where() }, '/'), 'mode', u8(0x800F196C), 'enemies', #enemies()); shot('arrived')
    for _ = 1, 12 do talk(40); run(50); if u8(0x800F196C) ~= 3 then break end end; shot('after scene') end
local a = me(); w16(a.st + 26, 250); w16(a.st + 24, 250); local z, m = where(); local en = {}; for _, w in ipairs(actors()) do en[#en + 1] = w.slot .. ':hp' .. w.hp .. '@' .. w.x .. ',' .. w.z end; say('room', z, m, 'enemies', #enemies(), table.concat(en, ' ')); shot('room')
for _, id in ipairs({ 22, 24, 40, 43 }) do local p = 0x8004B9DC + 52 * id + 13; w8(p, bit32or(u8(p), 0x80)) end; if math.random() < .6 then w8(0x8006002C, 22); w8(0x8006002D, 24); w8(0x80060030, 40) end
if #enemies() == 0 then                     -- walk about until the room's scene starts, and talk through it
    local w, h, ok = grid(); local tiles = {}; for _ = 1, 40 do local x, z = math.random(0, w - 1), math.random(0, h - 1); if ok(x, z) then local p = path(x, z); if p and #p > 3 then tiles[#tiles + 1] = { x, z, #p } end; wait() end end
    table.sort(tiles, function(p, q) return p[3] > q[3] end); say('walkable tiles', #tiles, 'far end', #tiles > 0 and tiles[1][1] .. ',' .. tiles[1][2] or '-')
    for try = 1, 14 do if #enemies() > 0 then break end; local t = tiles[try == 1 and 1 or math.random(#tiles)]; if not t then break end; local f0 = FRAME
        goto_tile(t[1], t[2], function() if #enemies() > 0 or FRAME - f0 > 420 or u8(TRANS) ~= 0 then return 'stop' end end); run(10); shot('walk' .. try)
        for _ = 1, 3 do if u8(0x800F196C) == 3 then for _ = 1, 40 do press('CIRCLE', 20); if u8(0x800F196C) ~= 3 then break end end; shot('scene') end end end
    say('after walking: enemies', #enemies(), 'room', where()) end
if os.getenv('VS_KEEP') then state('duel.sst'); ram('duel.bin'); say('kept'); return end
local n0 = #enemies()
for _ = 1, 400 do local es = enemies(); if #es < n0 then kills = kills + n0 - #es end; n0 = #es; if #es == 0 then run(200); press('CROSS', 30); es = enemies(); if #es == 0 then break end end
    local m = me(); table.sort(es, function(p, q) return (p.px - m.px) ^ 2 + (p.pz - m.pz) ^ 2 < (q.px - m.px) ^ 2 + (q.pz - m.pz) ^ 2 end); local e = es[1]
    if u8(0x800F196C) == 1 or u8(0x800F196C) == 0 then if (e.px - m.px) ^ 2 + (e.pz - m.pz) ^ 2 > 190 ^ 2 then local f0 = FRAME; local r = goto_tile(e.x, e.z, function() local q, en = me(), enemies(); for _, w in ipairs(en) do if (w.px - q.px) ^ 2 + (w.pz - q.pz) ^ 2 < 180 ^ 2 then return 'near' end end; if FRAME - f0 > 240 then return 'late' end end); if r ~= 'near' and r ~= 'late' then steer(e.px - m.px, e.pz - m.pz); run(20) end; hold(); run(2); if math.random() < .08 then press('SQUARE', 20) end end end
    press('CIRCLE', math.random(20, 60))
    if u8(0x800F196C) == 2 then fights = fights + 1; for _ = 1, math.random(0, 7) do press(({ 'DOWN', 'UP', 'DOWN', 'UP', 'LEFT', 'RIGHT', 'L1', 'R1' })[math.random(8)], math.random(1, 16)) end
        if shots < 2 then shots = shots + 1; shot('aim') end
        if math.random() < .12 then press('CROSS', 30) else press('CIRCLE', math.random(20, 40)); for _ = 1, math.random(0, 4) do press(({ 'CIRCLE', 'TRIANGLE' })[math.random(2)], math.random(5, 30)) end; run(40) end end
    if math.random() < .05 then hold('L2'); run(20); hold('L2', 'R1'); run(4); hold(); run(30) end
end
say('DONE no freeze: aims', fights, 'kills', kills, 'enemies left', #enemies(), 'room', where()); shot('end')
