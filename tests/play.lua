-- Scenario runner. VS_STATE = save state to start from, VS_SCENE = Lua file run as a coroutine, VS_OUT = output folder.
jit.off()   -- compiled code does not update the state LuaJIT uses for callbacks
local ffi, bit = require('ffi'), require('bit')
OUT = os.getenv('VS_OUT')
local pad, B = PCSX.SIO0.slots[1].pads[1], PCSX.CONSTS.PAD.BUTTON
B.L3, B.R3 = 1, 2        -- missing in the emulator's own table
local MAXF = tonumber(os.getenv('VS_FRAMES') or '20000')
PCSX.settings.spu.Speed = 0
FRAME = 0
-- memory
local mem = PCSX.getMemPtr()
local function at(a, t) return ffi.cast(t, mem + bit.band(tonumber(a), 0x1fffff)) end
function u8(a) return at(a, 'uint8_t*')[0] end
function s8(a) return at(a, 'int8_t*')[0] end
function u16(a) return at(a, 'uint16_t*')[0] end
function s16(a) return at(a, 'int16_t*')[0] end
function u32(a) return tonumber(at(a, 'uint32_t*')[0]) end
function s32(a) return at(a, 'int32_t*')[0] end
function w8(a, v) at(a, 'uint8_t*')[0] = v end
bit32or = bit.bor
function w16(a, v) at(a, 'uint16_t*')[0] = v end
function w32(a, v) at(a, 'uint32_t*')[0] = v end
function wait(n) for _ = 1, n or 1 do coroutine.yield() end end
local held = {}
function hold(...)   -- exactly these buttons are down from now on
    local want = {}; for _, b in ipairs({ ... }) do want[b] = true end
    for b in pairs(held) do if not want[b] then pad.clearOverride(B[b]) end end
    for b in pairs(want) do if not held[b] then pad.setOverride(B[b]) end end
    held = want
end
function tap(b, n, after) hold(b); wait(n or 4); hold(); wait(after or 10) end
function shot(tag)
    local ss = PCSX.GPU.takeScreenShot()
    local f = Support.File.open(string.format('%s/f%06d_%dx%d_%d.raw', OUT, FRAME, ss.width, ss.height, tonumber(ss.bpp)), 'TRUNCATE')
    f:writeMoveSlice(ss.data); f:close(); say('shot', tag or '')
end
function ram(name) local f = io.open(OUT .. '/' .. name, 'wb'); f:write(ffi.string(mem, 0x200000)); f:close() end
function state(name) local f = Support.File.open(OUT .. '/' .. name, 'TRUNCATE'); f:writeMoveSlice(PCSX.createSaveState()); f:close() end
function say(...) local t = { ... }; for i = 1, #t do t[i] = tostring(t[i]) end; print('@' .. FRAME .. ' ' .. table.concat(t, ' ')) end
-- game
ACTORS, ROOM, ZONE, YAW, TRANS = 0x800F1928, 0x800F1BF8, 0x800F1880, 0x800F19D0, 0x800F1968
function actors()
    local r, p = {}, u32(ACTORS)
    while p ~= 0 and #r < 16 do
        local e, st = u32(p + 68), u32(p + 60)
        r[#r + 1] = { ptr = p, slot = s32(p + 4), role = u16(p + 28), dead = u8(p + 40), x = u8(p + 44), z = u8(p + 46), st = st, ent = e,
            hp = st ~= 0 and s16(st + 24) or 0, px = e ~= 0 and s16(e + 0x1C) or 0, pz = e ~= 0 and s16(e + 0x20) or 0 }
        p = u32(p)
    end
    return r
end
function me() return actors()[1] end
function yaw() return bit.band(s32(YAW), 0xFFF) end
function where() return u32(ZONE), u32(ZONE + 52) end
if os.getenv('VS_HITLOG') then dofile(os.getenv('VS_HITLOG')) end   -- breakpoints must be made here, not inside the coroutine
local co, started = nil, false
local function run()
    local chunk = assert(loadfile(os.getenv('VS_SCENE')))
    co = coroutine.create(function() chunk(); end)
end
local function finish(msg) print(msg); PCSX.quit(0) end
L1 = PCSX.Events.createEventListener('ExecutionFlow::SaveStateLoaded', function() started = true; run() end)
local tick = 0
L2 = PCSX.Events.createEventListener('GPU::Vsync', function()
    tick = tick + 1
    if not started then
        if tick == 5 and os.getenv('VS_BOOT') then started = true; run(); return end   -- VS_BOOT: from power on, no save state
        if tick == 5 then
            local f = Support.File.open(os.getenv('VS_STATE'), 'READ'); assert(not f:failed(), 'no state file')
            print('load', PCSX.loadSaveState(f)); f:close()
        elseif tick > 600 then finish('STATE NEVER LOADED') end
        return
    end
    FRAME = FRAME + 1
    -- the game writes the room drawing's limits (near, far, texture halving) into its own program code; the emulator's fast mode kept running the old code (walls near the camera were missing: documentation/33)
    local code = u16(0x800980FC) + u16(0x8009810C) * 65536 + u16(0x80097590) * 4294967296
    if code ~= CODE then CODE = code; PCSX.invalidateCache() end
    local ok, err = coroutine.resume(co)
    u8(0); PCSX.getCPUCycles()   -- LuaJIT runs callbacks on the last state that used FFI: make that the main one, not the paused scene
    if not ok then print('SCENE ERROR ' .. tostring(err)); finish('DONE') end
    if coroutine.status(co) == 'dead' then finish('DONE') elseif FRAME >= MAXF then finish('DONE (frame limit)') end
end)
