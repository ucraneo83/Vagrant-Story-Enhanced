-- Steering and pathfinding on the room's own tile grid
local bit = require('bit')
local DIRS = { { 'DOWN', 0 }, { 'UP', 0x800 }, { 'LEFT', 0x400 }, { 'RIGHT', 0xC00 }, { 'DOWN', 0x200, 'LEFT' }, { 'DOWN', 0xE00, 'RIGHT' }, { 'UP', 0x600, 'LEFT' }, { 'UP', 0xA00, 'RIGHT' } }
function steer(dx, dz)          -- hold the d-pad direction closest to world direction (dx,dz)
    local best, bd
    for _, d in ipairs(DIRS) do
        local th = (d[2] + yaw() + 0x800) * math.pi / 2048
        local dot = -math.sin(th) * dx - math.cos(th) * dz
        if not best or dot > bd then best, bd = d, dot end
    end
    if best[3] then hold(best[1], best[3]) else hold(best[1]) end
end
bad = {}                        -- tiles learned to be impassable, per map
function grid()
    local c, t = u32(ROOM + 104), u32(ROOM + 108)
    local w, h = s16(c), s16(c + 2)
    local _, map = where()
    return w, h, function(x, z)
        if x < 0 or z < 0 or x >= w or z >= h then return false end
        if bad[map .. ':' .. x .. ':' .. z] then return false end
        local v = u32(t + 4 * (z * w + x))
        if bit.band(bit.rshift(v, 10), 7) == 5 then return false end
        local up = bit.rshift(v, 20)
        return up < 0x800 or bit.band(v, 0x4000) ~= 0 or bit.band(v, 0x1F) == 0, v
    end
end
function doors()
    local n, p, r = math.floor(u32(ROOM + 16) / 12), u32(ROOM + 112), {}
    for i = 0, n - 1 do
        local a = p + 12 * i; local t = u16(a + 2)
        r[#r + 1] = { znd = u8(a), mpd = u8(a + 1), x = bit.band(t, 31), z = bit.band(bit.rshift(t, 5), 31), s = bit.band(bit.rshift(t, 10), 7), flag = bit.band(u16(a + 6), 1023), need = u8(a + 4) }
    end
    return r
end
function path(tx, tz)           -- breadth-first; returns list of tiles
    local w, h, ok = grid(); local m = me(); local s = m.z * w + m.x; local prev, q, i = { [s] = -1 }, { s }, 1
    while q[i] do
        local c = q[i]; i = i + 1; local x, z = c % w, math.floor(c / w)
        if x == tx and z == tz then
            local r = {}; while c ~= s do table.insert(r, 1, { c % w, math.floor(c / w) }); c = prev[c] end
            return r
        end
        for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
            local nx, nz = x + d[1], z + d[2]; local n = nz * w + nx
            if not prev[n] and (ok(nx, nz) or (nx == tx and nz == tz)) and nx >= 0 and nz >= 0 and nx < w and nz < h then prev[n] = c; q[#q + 1] = n end
        end
    end
end
function goto_tile(tx, tz, stop)  -- 'ok' | 'room' (map changed) | 'nopath' | 'stuck' | whatever stop() returns
    local z0, m0 = where(); local fails = 0
    while true do
        local p = path(tx, tz); if not p then hold(); return 'nopath' end
        if #p == 0 then hold(); return 'ok' end
        local n, still, lx, lz = p[1], 0, nil, nil
        while true do
            local a = me(); local z, m = where()
            if z ~= z0 or m ~= m0 then hold(); return 'room' end
            local s = stop and stop(); if s then hold(); return s end
            local dx, dz = n[1] * 128 + 64 - a.px, n[2] * 128 + 64 - a.pz
            if math.abs(dx) < 26 and math.abs(dz) < 26 then wait(); break end        -- (always let a frame pass: the game's own tile follows late)
            steer(dx, dz); wait()
            if lx == a.px and lz == a.pz then still = still + 1 else still = 0 end
            lx, lz = a.px, a.pz
            if still == 60 then hold(); tap('CROSS', 4, 20) end     -- a message may be open
            if still > 110 then
                fails = fails + 1; bad[m .. ':' .. n[1] .. ':' .. n[2]] = true
                say('blocked at', a.x, a.z, 'towards', n[1], n[2]); shot('blocked'); if fails > 6 then hold(); return 'stuck' end
                break
            end
        end
    end
end
function settle()               -- wait until the new room is loaded and the player exists
    for _ = 1, 900 do
        wait(); local a = me()
        if a and a.ent ~= 0 and u8(TRANS) == 0 then wait(40); return true end
    end
end
function enemies() local r = {}; for _, a in ipairs(actors()) do if a.slot ~= 0 and a.st ~= 0 and a.dead == 0 and a.hp > 0 then r[#r + 1] = a end end; return r end
function describe()
    say('ROOM', where()); for _, d in ipairs(doors()) do say('  door to', d.znd, d.mpd, 'at', d.x, d.z, 'surface', d.s, 'flag', d.flag, d.need) end
    for _, a in ipairs(actors()) do say('  actor', a.slot, 'role', a.role, 'tile', a.x, a.z, 'hp', a.hp, 'str', a.st ~= 0 and u16(a.st + 34) or '-') end
end
