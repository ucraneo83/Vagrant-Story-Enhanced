-- VS_HITLOG file: logs the colour commands (palettes, sky, tint) as the PlayStation runs them. Needs VS_FLAGS="-interpreter -debugger" and a state from scene_prologue.lua
local function a(n) return tonumber(require('ffi').cast('int32_t', PCSX.getRegisters().GPR.n[n])) end
local function s16v(v) v = bit32and(v, 0xffff); return v > 32767 and v - 65536 or v end
bit32and = require('bit').band
BPS = {}
for name, x in pairs({ clut = { 0x80047280, 'slot' }, sky = { 0x800478e0 }, tint = { 0x80047fc0, 'slot' }, skyfade = { 0x800472d0 }, skyset = { 0x8008EB30 } }) do
    BPS[name] = PCSX.addBreakpoint(x[1], 'Exec', 4, name, function()
        local sp = a('sp'); if name == 'skyset' then say(name, string.format('%06x', u32(a('a0'))), string.format('%06x', u32(a('a0') + 16)))
        elseif name == 'skyfade' then say(name, a('a0'), string.format('%06x', u32(a('a1'))))
        elseif x[2] then say(name, 'mode', a('a0'), 'dur', a('a1'), 'slot', a('a2'), 'rgb', s16v(a('a3')), s16v(s32(sp + 16)), s16v(s32(sp + 20)))
        else say(name, 'mode', a('a0'), 'dur', a('a1'), 'rgb', a('a2'), a('a3'), s32(sp + 16)) end
    end)
end
