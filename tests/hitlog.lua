-- Logs every call of the game's getPhysicalAttackDamage to VS_OUT/hits.bin. Needs -interpreter -debugger.
-- record: 'HIT1', frame, rand, applyStatuses, nHit, attack-defense, result, srcActor, tgtActor, tgtLimb, action(52), srcStats(2404), tgtStats(2404), srcDrawn, tgtDrawn
local ffi, bit = require('ffi'), require('bit')
local mem = PCSX.getMemPtr(); local cur; HITS, HITS_REAL = 0, 0
local out = io.open(OUT .. '/hits.bin', 'wb')
local function reg() return PCSX.getRegisters().GPR.n end
local function grab(a, n) return ffi.string(mem + bit.band(tonumber(a), 0x1fffff), n) end
local function i32(v) return ffi.string(ffi.new('int32_t[1]', tonumber(v)), 4) end
local function actorPtr(i) for _, a in ipairs(actors()) do if a.slot == i then return a end end end
BP1 = PCSX.addBreakpoint(0x80081148, 'Exec', 4, 'dmg in', function()
    local g = reg(); local sp = tonumber(g.sp)
    cur = { act = tonumber(g.a0), src = u8(g.a1), tgt = u8(g.a2), limb = s8(tonumber(g.a2) + 1), n = tonumber(g.a3), rnd = s32(sp + 16), app = s32(sp + 20) }
    local s, t = actorPtr(cur.src), actorPtr(cur.tgt)
    if s and t then cur.S, cur.T, cur.sd, cur.td = grab(s.st, 2404), grab(t.st, 2404), u32(s.ptr + 32), u32(t.ptr + 32) end
    cur.A = grab(cur.act, 52)
end)
BP2 = PCSX.addBreakpoint(0x8008187c, 'Exec', 4, 'dmg mid', function() if cur then cur.raw = bit.arshift(tonumber(ffi.cast('int32_t', reg().a1)), 16) end end)
BP3 = PCSX.addBreakpoint(0x800819c8, 'Exec', 4, 'dmg out', function()
    if cur and cur.S then
        cur.res = tonumber(ffi.cast('int16_t', reg().v0))
        out:write('HIT1', i32(FRAME), i32(cur.rnd), i32(cur.app), i32(cur.n), i32(cur.raw), i32(cur.res), i32(cur.src), i32(cur.tgt), i32(cur.limb), cur.A, cur.S, cur.T, i32(cur.sd), i32(cur.td)); out:flush()
        HITS = HITS + 1
        if cur.rnd ~= 0 then HITS_REAL = HITS_REAL + 1; say('HIT', cur.src, '->', cur.tgt, 'limb', cur.limb, 'action', cur.A:byte(1), 'attack-defense', cur.raw, 'damage', cur.res) end
    end
    cur = nil
end)
