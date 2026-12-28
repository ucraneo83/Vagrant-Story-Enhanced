-- L2 ring weapon switch. Needs VS_OFF (inventory offsets). VS_KIND picks the second weapon: class:id:model
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local ofs = {}; for v in os.getenv('VS_OFF'):gmatch('%d+') do ofs[#ofs + 1] = tonumber(v) end
INV, IDX, BL, GR, WE = ofs[1], ofs[2], ofs[3], ofs[4], ofs[5]
function pin() local a = me(); if a and a.st ~= 0 then w16(a.st + 26, 999); w16(a.st + 24, 999) end; for _, e in ipairs(enemies()) do w16(e.st + 34, 0); w16(e.st + 26, 999); w16(e.st + 24, 999) end end
function run(n) for _ = 1, n do wait(); pin() end end
function press(b, k) hold(b); run(4); hold(); run(k or 20) end
function copy(d, a, n) for i = 0, n - 1 do w8(d + i, u8(a + i)) end end
function give(slot, class, id, model)      -- weapon slot 2..8 from the starting one
    local b, g, w, k = INV + BL, INV + GR, INV + WE, slot - 1
    copy(b + 44 * k, b, 44); w8(b + 44 * k, id); w8(b + 44 * k + 1, id); w8(b + 44 * k + 2, model); w8(b + 44 * k + 3, class); w8(b + 44 * k + 42, slot); w8(b + 44 * k + 43, slot)
    copy(g + 16 * k, g, 16); w16(g + 16 * k + 12, slot); w16(g + 16 * k + 14, slot)
    copy(w + 32 * k, w, 32); w8(w + 32 * k, slot); w8(w + 32 * k + 1, slot); w8(w + 32 * k + 2, slot); w8(w + 32 * k + 3, 0); w8(w + 32 * k + 8, 0x09 + slot)
end
function info() local a = me(); local W = a.st + 60; return 'slot ' .. u8(W + 0x10D) .. ' class ' .. u8(a.ptr + 37) .. ' drawn ' .. u32(a.ptr + 32) .. ' dp ' .. u16(W + 0x114) .. ' pp ' .. u16(W + 0x110) end
function ring(taps, button)               -- hold L2, tap, let go; returns frames until control is back
    hold('L2'); run(20); for _ = 1, taps do hold('L2', button or 'R1'); run(4); hold('L2'); run(12) end
    if SHOW then shot('ring') end; hold(); local n = 0; repeat run(1); n = n + 1 until (u8(0x800F196C) ~= 6 and n > 2) or n > 600; return n
end
if os.getenv('VS_MAIN') then assert(loadfile(os.getenv('VS_MAIN')))(); return end
run(5); give(2, 1, 1, 1); SHOW = true; say('before', info()); shot('before')
local n = ring(1); say('after R1', info(), 'frames', n); run(40); shot('after')
press('CIRCLE', 60); shot('drawn'); say('drawn', info()); n = ring(1); say('back', info(), 'frames', n); run(40); shot('back')
n = ring(1, 'L1'); say('L1', info(), 'frames', n); n = ring(2); say('two taps = same', info(), 'frames', n); run(30); shot('end')
