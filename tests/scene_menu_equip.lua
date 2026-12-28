-- Gives the save a second weapon (a dagger built from the starting blade) and shows the main menu, to find the way to it.
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local ffi = require('ffi')
local INV, IDX, BL, GR, WE, IB, IW, IG = unpack((function() local t = {}; for v in os.getenv('VS_OFF'):gmatch('%d+') do t[#t + 1] = tonumber(v) end; return t end)())
local function pin() local a = me(); if a and a.st ~= 0 then w16(a.st + 26, 999); w16(a.st + 24, 999) end; for _, e in ipairs(enemies()) do w16(e.st + 34, 0) end end
function run(n) for _ = 1, n do wait(); pin() end end
function press(b, k) hold(b); run(4); hold(); run(k or 20) end
function hex(a, n) local s = ''; for i = 0, n - 1 do s = s .. string.format('%02x', u8(a + i)) end; return s end
run(5); say('weapon1', hex(INV + WE, 32), 'blade1', hex(INV + BL, 44), 'grip1', hex(INV + GR, 16), 'idx', hex(IDX + IW, 8), hex(IDX + IB, 4), hex(IDX + IG, 4))
if os.getenv('VS_GO') then return end
-- weapon 2: a dagger (class 1, model 1) made from the starting blade and grip
local function copy(d, a, n) for i = 0, n - 1 do w8(d + i, u8(a + i)) end end
function add_dagger()
    local b, g, w = INV + BL, INV + GR, INV + WE
    copy(b + 44, b, 44); w8(b + 44, 1); w8(b + 45, 1); w8(b + 46, 1); w8(b + 47, 1); w8(b + 44 + 42, 2); w8(b + 44 + 43, 2)
    copy(g + 16, g, 16); w16(g + 16 + 12, 2); w16(g + 16 + 14, 2)
    copy(w + 32, w, 32); w8(w + 32, 2); w8(w + 33, 2); w8(w + 34, 2); w8(w + 35, 0); w8(w + 32 + 8, 0x0D)
end
add_dagger(); local t0 = FRAME
local function who() return 'class ' .. u8(me().ptr + 37) .. ' equipped ' .. u8(INV + WE + 3) .. u8(INV + WE + 35) end
for step in (os.getenv('VS_STEPS') or ''):gmatch('[^,]+') do
    if step == "WAIT" then local c, n = u8(me().ptr + 37), 0; while u8(me().ptr + 37) == 2 and n < 400 do run(1); n = n + 1 end; say("class changed after", n) end
    local b, k = step:match('^(%a+)(%d*)$'); if b ~= "WAIT" then press(b, tonumber(k) or 60) end; shot(b); say(step, 'at', FRAME - t0, who())
end
