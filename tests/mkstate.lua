-- Boots to the first controllable moment and writes a save state (raw protobuf slice) to VS_OUT/start.sst
local out = os.getenv('VS_OUT'); local stop = tonumber(os.getenv('VS_FRAMES') or '4400')
local pad = PCSX.SIO0.slots[1].pads[1]; local B = PCSX.CONSTS.PAD.BUTTON
PCSX.settings.spu.Speed = 0
local f = 0
L = PCSX.Events.createEventListener('GPU::Vsync', function()
    f = f + 1
    -- presses stop once gameplay is near, so the player is left standing in normal mode
    local on = f >= 900 and f < 3600
    if on and f % 200 < 6 then pad.setOverride(B.START) else pad.clearOverride(B.START) end
    if on and f % 200 >= 100 and f % 200 < 106 then pad.setOverride(B.CIRCLE) else pad.clearOverride(B.CIRCLE) end
    if f == stop then
        local ss = PCSX.GPU.takeScreenShot()
        local g = Support.File.open(string.format('%s/f%06d_%dx%d_%d.raw', out, f, ss.width, ss.height, tonumber(ss.bpp)), 'TRUNCATE'); g:writeMoveSlice(ss.data); g:close()
        g = Support.File.open(out .. '/start.sst', 'TRUNCATE'); g:writeMoveSlice(PCSX.createSaveState()); g:close()
        g = io.open(out .. '/ram.bin', 'wb'); g:write(require('ffi').string(PCSX.getMemPtr(), 0x200000)); g:close()
        print('DONE'); PCSX.quit(0)
    end
end)
