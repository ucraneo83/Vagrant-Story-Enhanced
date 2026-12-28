-- Headless boot test. Settings come from the environment:
--   VS_OUT     output folder
--   VS_FRAMES  frame at which to stop
--   VS_SHOT    screenshot interval in frames
--   VS_KEYS    "frame:BUTTON:length,..." scripted presses; "from-to/every:BUTTON:length" repeats
local out = os.getenv('VS_OUT')
local last = tonumber(os.getenv('VS_FRAMES') or '3000')
local every = tonumber(os.getenv('VS_SHOT') or '300')
local pad = PCSX.SIO0.slots[1].pads[1]
local B = PCSX.CONSTS.PAD.BUTTON
local press = {}
for item in (os.getenv('VS_KEYS') or ''):gmatch('[^,]+') do
    local a, b, n, name, len = item:match('^(%d+)-(%d+)/(%d+):(%w+):(%d+)$')
    if not a then
        a, name, len = item:match('^(%d+):(%w+):(%d+)$')
        b, n = a, 1
    end
    assert(a and B[name], 'bad key entry: ' .. item)
    for f = tonumber(a), tonumber(b), tonumber(n) do press[#press + 1] = { f, f + tonumber(len), name } end
end

local function save(name, slice)
    local f = Support.File.open(out .. '/' .. name, 'TRUNCATE')
    f:writeMoveSlice(slice)
    f:close()
end
local ffi = require('ffi')
local function dumpRam(name)
    local f = io.open(out .. '/' .. name, 'wb')
    f:write(ffi.string(PCSX.getMemPtr(), 0x200000))
    f:close()
end

PCSX.settings.spu.Speed = 0   -- no real-time limit
local frame = 0
listener = PCSX.Events.createEventListener('GPU::Vsync', function()
    frame = frame + 1
    local want, all = {}, {}
    for _, p in ipairs(press) do
        all[p[3]] = true
        if frame >= p[1] and frame < p[2] then want[p[3]] = true end
    end
    for name in pairs(all) do
        if want[name] then pad.setOverride(B[name]) else pad.clearOverride(B[name]) end
    end
    if frame % every == 0 or frame == last then
        local ss = PCSX.GPU.takeScreenShot()
        save(string.format('f%06d_%dx%d_%d.raw', frame, ss.width, ss.height, tonumber(ss.bpp)), ss.data)
        print(string.format('frame %d pc=%08x', frame, tonumber(PCSX.getRegisters().pc)))
    end
    if frame == last then
        dumpRam('ram.bin')
        print('DONE')
        PCSX.quit(0)
    end
end)
