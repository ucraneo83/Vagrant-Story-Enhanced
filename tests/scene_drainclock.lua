-- How fast does the drain clock (0x800E8490, 0-719) really run with the weapon drawn? Counts its ticks, the PP lost, and the frames it stands still.
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local N, T = tonumber(os.getenv('VS_SECS') or '60') * 60, 0x800E8490
local function pin() for _, a in ipairs(actors()) do if a.st ~= 0 then w16(a.st + 26, 999); w16(a.st + 24, 999) end end end
local function run(n) for _ = 1, n do wait(); pin() end end
run(2); if u32(me().ptr + 32) == 0 then hold('CIRCLE'); run(4); hold(); run(60) end; local W = me().st + 60; w16(W + 0x110, 130)
local last, sum, still, idle, vpf, longest = u32(T), 0, 0, 0, {}, 0
for _ = 1, N do run(1); local t = u32(T); local v = u32(0x8005E24C); vpf[v] = (vpf[v] or 0) + 1
    if t == last then idle = idle + 1; if idle > longest then longest = idle end; if idle > 6 then still = still + 1 end else sum = sum + (t - last) % 720; idle = 0 end; last = t end
local s = ''; for k, v in pairs(vpf) do s = s .. k .. ':' .. v .. ' ' end
say('drawn', u32(me().ptr + 32), 'enemies', #enemies(), 'seconds', N / 60, 'ticks', sum, 'expected at 60/s', N, 'frames standing still', still, 'longest', longest, 'PP lost', 130 - u16(W + 0x110), 'drains by ticks', math.floor(sum / 180), 'vpf', s)
