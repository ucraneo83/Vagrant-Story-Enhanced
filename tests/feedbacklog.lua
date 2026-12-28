-- For scene_prologue.lua / scene_warp.lua (VS_HITLOG): says every change of the frame buffer effect (state, blend, tint, offset, scale, depth, previous frame)
local last, n = '', 0
FBL = PCSX.Events.createEventListener('GPU::Vsync', function()
    n = n + 1; local s = string.format('state %d blend %d tint %06x offset %d,%d scale %d,%d depth %d prev %d roll %d', u32(0x800F1B98), u32(0x800F1B9C), u32(0x800F1A78) % 0x1000000, s32(0x800F1A68), s32(0x800F1A6C), s32(0x800F1A30), s32(0x800F1A34), u32(0x800F1A44), u32(0x800F1A40), s16(0x800F1A2C))
    if s ~= last and n > 300 and u32(0x800F1B98) < 9 then print('@' .. n .. ' zone ' .. u32(ZONE) .. ' FB ' .. s); last = s end
end)
