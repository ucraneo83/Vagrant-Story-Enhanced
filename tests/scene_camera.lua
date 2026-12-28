-- Right stick camera. An analog pad is simulated: PadInfoMode answers 7 and the stick bytes are written into the pad buffer (4 right X, 5 right Y, 6 left X, 7 left Y).
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local BUF, S, MODE = 0x8005DFF0, 0x800F19D0, 0x800F18F0
w32(0x8002B95C, 0x03E00008); w32(0x8002B960, 0x24020007); PCSX.invalidateCache()
local st = { 128, 128, 128, 128 }
_G.STICK = PCSX.Events.createEventListener('GPU::Vsync', function() for i = 1, 4 do w8(BUF + 3 + i, st[i]) end end)
local function run(n) for _ = 1, n do wait(); for _, a in ipairs(actors()) do if a.st ~= 0 then w16(a.st + 26, 999); w16(a.st + 24, 999) end end end end
local function stick(x, y, n) st[1], st[2] = x, y; run(n); st[1], st[2] = 128, 128; run(6) end
local function press(b, n) hold(b); run(4); hold(); run(n) end
local function info(t) say(t, 'yaw', yaw(), 'pitch', s32(S + 4), 'distance', s32(S + 8), 'mode', u32(MODE), 'turning', s32(S + 16)) end
run(10); info('start'); shot('start'); stick(255, 128, 40); info('right 40 frames'); shot('right')
if u32(MODE) == 1 or u32(MODE) == 7 or os.getenv('VS_STOCK') then run(60); info('stock: after a right push'); shot('stockfp'); stick(128, 0, 30); info('stock: up'); shot('stockup'); return end
stick(0, 128, 40); info('left 40 frames (back)'); stick(180, 128, 40); info('gentle right'); stick(165, 165, 40); info('inside the dead zone')
stick(128, 0, 60); info('up'); shot('up'); stick(128, 255, 160); info('down'); shot('down'); stick(128, 0, 65); info('up again')
for _, b in ipairs({ 'L1', 'R1', 'R1', 'L1' }) do stick(255, 128, 9); info('before ' .. b); press(b, 70); info(b); if yaw() % 512 ~= 0 then say('ERROR not on a 45 degree line') end end
stick(170, 128, 5); info('just off a line'); press('L1', 70); info('L1'); stick(80, 128, 5); info('just off a line'); press('R1', 70); info('R1')
for _ = 1, 120 do stick(255, 128, 4); if s32(S) < 0 or s32(S) > 4095 then say('ERROR yaw out of range', s32(S)); break end end; info('many turns')
press('START', 90); info('first person'); shot('fp'); stick(255, 128, 20); info('fp right'); shot('fpright'); stick(128, 0, 20); info('fp up'); shot('fpup'); stick(128, 255, 40); info('fp down'); shot('fpdown')
hold('R3'); run(4); hold(); run(90); info('R3 leaves'); shot('back'); hold('R3'); run(4); hold(); run(90); info('R3 opens'); press('CROSS', 90); info('cross leaves')
local a = me(); st[4] = 0; run(40); st[4] = 128; run(10); local b = me(); say('left stick still walks', a.px ~= b.px or a.pz ~= b.pz)
