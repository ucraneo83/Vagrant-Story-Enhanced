-- The last boss left to attack: everybody is healed (the boss kept at VS_HP of his 999, his special attacks come when he is hurt), a picture every VS_STEP frames of VS_LEN. VS_DEST, VS_STORY as in scene_ghost.lua
assert(loadfile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'))()
local z1, m1 = os.getenv('VS_DEST'):match('^(%d+):(%d+)$'); z1, m1 = tonumber(z1), tonumber(m1); local step, len, hp = tonumber(os.getenv('VS_STEP') or '20'), tonumber(os.getenv('VS_LEN') or '6000'), tonumber(os.getenv('VS_HP') or '300')
local function flags() for i, v in (os.getenv('VS_STORY') or ''):gmatch('(%d+)=(%-?%d+)') do w8(0x80061598 + tonumber(i), tonumber(v) % 256) end end
wait(3); flags(); local p = u32(ROOM + 112); w8(p, z1); w8(p + 1, m1); w8(p + 4, 0); local d = doors()[1]; goto_tile(d.x, d.z); for _ = 1, 900 do wait(1); if u32(ZONE) == z1 then break end end
flags(); local seen = 0
for f = 1, len do
    wait(1)
    for _, a in ipairs(actors()) do if a.st ~= 0 and a.hp > 0 then w16(a.st + 26, 999); w16(a.st + 24, a.slot == 0 and 999 or hp); w16(a.st + 28, 200); w16(a.st + 30, 200) end end
    if f % step == 0 and f >= tonumber(os.getenv('VS_FROM') or '0') then seen = seen + 1; shot(string.format('b%05d', f)) end
end
say('pictures', seen, 'actors', #actors())
