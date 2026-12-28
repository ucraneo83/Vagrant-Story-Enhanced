-- Study only. Makes a save in the real DATA menu on a COPIED card and times each phase (saveFile's own state variable). VS_KILL=n stops the console n frames into the write.
assert(loadfile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'))()
local SF, KILL = tonumber(os.getenv('VS_SF')), tonumber(os.getenv('VS_KILL') or '0')
local function run(n) for _ = 1, n do wait() end end
local function press(b, k) hold(b); run(4); hold(); run(k) end
run(5); w32(0x8008A4FC, 0x03E00008); w32(0x8008A500, 0x24020001); PCSX.invalidateCache()
press('TRIANGLE', 80); for _ = 1, 3 do press('DOWN', 14) end; press('CIRCLE', 400); shot('data'); press('CIRCLE', 200); shot('save1')
local last, t0, phase, n = nil, 0, {}, 0
local function watch(frames) for _ = 1, frames do wait(); n = n + 1; local s = u8(SF); if s ~= last then say('frame', n, 'saveFile state', last or '-', '->', s, 'after', n - t0); last, t0 = s, n end
    if KILL > 0 and s == 2 and n - t0 >= KILL then say('KILL during write', n - t0); PCSX.quit(9); run(5) end end end
local function key(b, k) hold(b); watch(4); hold(); watch(k) end
key('CIRCLE', 260); if os.getenv('VS_NEW') then key('DOWN', 30) end; shot('pick'); key('CIRCLE', 120); if not os.getenv('VS_NEW') then key('UP', 30); shot('prompt'); key('CIRCLE', 1) end
watch(1100); shot('done')
