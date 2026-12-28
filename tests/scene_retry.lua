-- Study only, nothing of this is in the game: the game's own snapshot (vs_main_captureSaveState) is taken in one room and copied to the side; Ashley dies in
-- another room; on the Game Over screen the snapshot is put back and the game's own prologue-restart path is taken. No memory card is touched.
local bit = require('bit'); dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local SEC = { { 0x80061598, 1088 }, { 0x8005FFB8, 32 }, { 0x8005FFD8, 72 }, { 0x80060020, 32 }, { 0x80060068, 256 }, { 0x80060168, 3840 }, { 0x800619D8, 176 }, { 0x80061068, 12 }, { 0x8005FEA0, 276 }, { 0x80060064, 4 }, { 0x80061078, 1312 }, { 0x80060040, 36 } }
local function jal(a) return 0x0C000000 + bit.band(bit.rshift(a, 2), 0x3FFFFFF) end
local ofs = {}; for v in os.getenv('VS_OFF'):gmatch('%d+') do ofs[#ofs + 1] = tonumber(v) end; local INV = 0x80060168; say('inventory at', string.format('%08x', ofs[1]))
local STUB, FLAG = 0x800F9000, 0x800F9100
for i, v in ipairs({ 0x27BDFFE8, 0xAFBF0010, 0xAFA40014, 0x3C088010, 0x8D099100, 0x11200003, 0xAD009100, jal(0x80042CB0), 0, 0x8FA40014, jal(0x8004261C), 0, 0x8FBF0010, 0x03E00008, 0x27BD0018 }) do w32(STUB + 4 * (i - 1), v) end
w32(FLAG, 0); w32(0x800762FC, jal(STUB)); PCSX.invalidateCache()
local function run(n) for _ = 1, n do wait() end end
local function press(b, k) hold(b); run(4); hold(); run(k) end
local function grab() local t = {}; for _, s in ipairs(SEC) do local b = {}; for i = 0, s[2] - 1 do b[i] = u8(s[1] + i) end; t[#t + 1] = b end; return t end
local function info() local m = me(); local z, r = where(); return 'room ' .. z .. '/' .. r .. ' tile ' .. m.x .. ',' .. m.z .. ' hp ' .. s16(m.st + 24) .. '/' .. s16(m.st + 26) .. ' str ' .. u16(m.st + 34) .. ' weapon dp ' .. u16(m.st + 60 + 0x114) .. ' enemies ' .. #enemies() end
local function pin() local m = me(); if m and m.st ~= 0 and m.hp > 0 then w16(m.st + 24, 222) end end
run(5); w16(me().st + 26, 777); w16(me().st + 24, 222); w16(me().st + 34, 111); say('start', info())
local z0, m0 = where(); local dz; for _, d in ipairs(doors()) do local r = goto_tile(d.x, d.z, pin); run(5); if r == 'room' then dz = d; break end; for _ = 1, 120 do run(1); pin(); local z, m = where(); if m ~= m0 or z ~= z0 then dz = d; break end end; if dz then break end end
settle(); run(60); pin(); run(5); say('checkpoint in', info()); w32(FLAG, 1); run(3); say('snapshot taken', u32(FLAG) == 0); local snap = grab(); local at = info(); shot('checkpoint')
local z1, m1 = where(); for _, d in ipairs(doors()) do if d.mpd == m0 or true then goto_tile(d.x, d.z, pin); local gone = false; for _ = 1, 150 do run(1); pin(); local z, m = where(); if z ~= z1 or m ~= m1 then gone = true; break end end; if gone then break end end end
settle(); run(60); for i = 0, 43 do w8(INV + 640 + 44 + i, 0xAA) end; w16(me().st + 34, 55); say('later in', info()); shot('later'); w16(me().st + 24, 0); run(30)
for _ = 1, 1500 do run(1); if u8(0x80061598 + 0xA4 - 0x0) ~= 0 and u32(0x80108CE8) == 0x27BDFFD8 then break end end
run(500); shot('gameover'); say('game over screen')
w32(0x801085B0, 0x03E00008); w32(0x801085B4, 0x00001021); PCSX.invalidateCache()       -- "still loading"
local INTRO = tonumber(os.getenv('VS_INTRO')); w8(INTRO, 1); local function st(t) if t:match('^r') and u8(0x800F4E70 + 7) == 0 then return end; local b = {}; for i = 0, 13 do b[#b + 1] = u8(0x800F4E70 + i) end; say(t, 'menu states', table.concat(b, ' '), 'intro', u8(INTRO), 'clear', u8(0x80061598), 'stub', string.format('%08X %08X', u32(0x801085B0), u32(0x801085B4))) end
st('before'); hold('CIRCLE'); run(4); hold(); for k = 1, 12 do run(12); st('t' .. k * 12) end; shot('chosen')
for i, s in ipairs(SEC) do for k = 0, s[2] - 1 do w8(s[1] + k, snap[i][k]) end end; w8(0x80060068 + tonumber(os.getenv('VS_PEND')), 1); w8(0x80061598 + 164, 1)      -- still Game Over until the restart itself clears it

w32(0x801085B4, 0x24020001); PCSX.invalidateCache(); for k = 1, 10 do run(40); st('r' .. k * 40) end; settle(); run(120); shot('back')
say('back in', info()); say('same place and stats as the checkpoint', info() == at and 'ok' or 'DIFFERS'); local d = 0; for k = 0, 3839 do if u8(INV + k) ~= snap[6][k] then d = d + 1 end end; say('inventory bytes that differ', d)
hold('CIRCLE'); run(4); hold(); run(90); say('weapon drawn after it', u32(me().ptr + 32)); hold('UP'); run(60); hold(); run(10); say('can move', info()); shot('end')
