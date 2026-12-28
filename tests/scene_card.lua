-- Memory card work through the real DATA menu. The harness only answers "yes" to the game's "is this a save room" check.
assert(loadfile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'))()
local function run(n) for _ = 1, n do wait() end end
local function press(b, k) hold(b); run(4); hold(); run(k) end
run(5); w32(0x8008A4FC, 0x03E00008); w32(0x8008A500, 0x24020001); PCSX.invalidateCache()
if os.getenv('VS_MARK') then w16(me().st + 24, 123); w16(me().st + 26, 321); w16(me().st + 34, 111) end   -- recognizable values
local function who() local s = me().st; return 'hp ' .. s16(s + 24) .. '/' .. s16(s + 26) .. ' str ' .. u16(s + 34) .. ' weapon ' .. u8(s + 60 + 0x10D) .. ' dp ' .. u16(s + 60 + 0x114) end
say('start', who())
for st in os.getenv('VS_STEPS'):gmatch('[^,]+') do local b, k = st:match('^(%a+)(%d+)$'); if b == 'WAIT' then run(tonumber(k)) else press(b, tonumber(k)) end; shot(st) end
local a = me(); say('end', a and a.st ~= 0 and who() or 'no Ashley', 'room', where()); shot('end')
