-- Phantom Points over VS_SECS seconds with the weapon drawn, then put away. Start value 100.
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local N = tonumber(os.getenv('VS_SECS') or '36') * 60
local function run(n) for _ = 1, n do wait(); for _, a in ipairs(actors()) do if a.st ~= 0 then w16(a.st + 26, 999); w16(a.st + 24, 999) end end end end
local function drawn() return u32(me().ptr + 32) end
local function press(b, k) hold(b); run(4); hold(); run(k) end
run(2); if drawn() == 0 then press('CIRCLE', 60) end; local W = me().st + 60
w16(W + 0x110, 100); local mp = u16(me().st + 28); run(N); say('drawn', drawn(), 'seconds', N / 60, 'PP 100 ->', u16(W + 0x110), 'max', u16(W + 0x112)); shot('drawn')
for _ = 1, 4 do if drawn() == 0 then break end; press('CROSS', 90) end
w16(W + 0x110, 100); run(N / 2); say('drawn', drawn(), 'seconds', N / 120, 'PP 100 ->', u16(W + 0x110))
