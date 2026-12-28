-- Study only. Opens DATA > LOAD on a COPIED card and shows the files the game finds.
assert(loadfile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'))()
local function run(n) for _ = 1, n do wait() end end
local function press(b, k) hold(b); run(4); hold(); run(k) end
run(5); press('TRIANGLE', 80); for _ = 1, 3 do press('DOWN', 14) end; press('CIRCLE', 400); press('DOWN', 20); press('CIRCLE', 200); press('CIRCLE', 300); shot('files'); press('CIRCLE', 200); shot('load')
