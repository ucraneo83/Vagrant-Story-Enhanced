-- One swap to weapon class VS_CLASS by VS_WAY (ring or menu), then dumps everything about Ashley. Loaded by scene_switch.lua.
local ffi = require('ffi'); local mem = PCSX.getMemPtr()
local KIND = { { 1, 1 }, { 13, 14 }, { 25, 28 }, { 35, 35 }, { 51, 55 }, { 57, 57 }, { 63, 63 }, { 72, 72 }, { 85, 85 } }
local c, way = tonumber(os.getenv('VS_CLASS')), os.getenv('VS_WAY')
run(5); give(2, c, KIND[c][1], KIND[c][2]); w16(me().st + 60 + 0x114, 9999); w16(me().st + 60 + 0x110, 33)   -- some wear and PP to carry over
local W = me().st + 60; local t = 0
if way == 'ring' then t = ring(1)
else
    press('TRIANGLE', 80); press('CIRCLE', 90); press('CIRCLE', 80); press('CIRCLE', 80); press('DOWN', 20); press('DOWN', 20); press('CIRCLE', 20)
    run(150); for _ = 1, 8 do if u8(0x800F196C) == 1 then break end; press('CROSS', 60) end
end
run(120); say(way, c, info(), 'state', u8(0x800F196C), 'frames', t); shot('done')
local f = io.open(OUT .. '/dump.bin', 'wb')
local function put(a, n) f:write(ffi.string(mem + tonumber(a) % 0x200000, n)) end
put(me().st, 2404); put(INV, 0x1870); put(me().ptr, 80); put(u32(0x800F4538), 0x704); put(u32(0x800F4588), 0x40); f:close()
press('CIRCLE', 90); shot('drawn')
