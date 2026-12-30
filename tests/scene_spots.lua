-- The same spots and camera sides as tests/spots_pc.py, on the emulated PlayStation: VS_DEST = "ZONE:ROOM" (through the first door), VS_SPOTS = file with "x,y,z x,y,z ...", VS_STORY as in scene_warp.lua
assert(loadfile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'))()
local z1, m1 = os.getenv('VS_DEST'):match('^(%d+):(%d+)$'); z1, m1 = tonumber(z1), tonumber(m1); local S = 0x800F19D0
wait(3); local p = u32(ROOM + 112); w8(p, z1); w8(p + 1, m1); w8(p + 4, 0); local d = doors()[1]; goto_tile(d.x, d.z); for _ = 1, 900 do wait(1); if u32(ZONE) == z1 then break end end
for i, v in (os.getenv('VS_STORY') or ''):gmatch('(%d+)=(%-?%d+)') do w8(0x80061598 + tonumber(i), tonumber(v) % 256) end
settle(); for _ = 1, 600 do if u8(0x800F4C34) == 0 then break end; hold('CIRCLE'); wait(4); hold(); wait(12) end; say('zone', where())
wait(150); local n = 0
for x, y, z in io.open(os.getenv('VS_SPOTS')):read('*a'):gmatch('(%-?%d+),(%-?%d+),(%-?%d+)') do
    local e = me().ent
    for yw in (os.getenv('YAWS') or '512,1536,2560,3584'):gmatch('%d+') do yw = tonumber(yw)
        for _ = 1, 3 do w16(e + 0x1C, tonumber(x) % 65536); w16(e + 0x1E, tonumber(y) % 65536); w16(e + 0x20, tonumber(z) % 65536); w32(S, yw); wait(6) end
        for _, a in ipairs(actors()) do if a.st ~= 0 then w16(a.st + 24, 999) end end; shot(string.format('s%03d_%04d', n, yw)); wait(1)
    end
    n = n + 1
end
say('spots', n)
