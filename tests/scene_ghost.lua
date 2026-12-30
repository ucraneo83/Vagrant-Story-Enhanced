-- A fight in one room, filmed closely: VS_DEST = "ZONE:ROOM" (through the first door), VS_STORY "INDEX=VALUE ..." as in scene_warp.lua, VS_HITS attacks, a picture every VS_STEP frames. Nobody's HP goes down for good (999), except with VS_KILL: the foe has 1 HP from that attack on. VS_STRONG: Ashley's strength, intelligence and agility 400, no risk.
assert(loadfile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'))()
local z1, m1 = os.getenv('VS_DEST'):match('^(%d+):(%d+)$'); z1, m1 = tonumber(z1), tonumber(m1); local step, N, kill = tonumber(os.getenv('VS_STEP') or '6'), tonumber(os.getenv('VS_HITS') or '6'), tonumber(os.getenv('VS_KILL') or '99')
wait(3); local p = u32(ROOM + 112); w8(p, z1); w8(p + 1, m1); w8(p + 4, 0); local d = doors()[1]; goto_tile(d.x, d.z); for _ = 1, 900 do wait(1); if u32(ZONE) == z1 then break end end
for i, v in (os.getenv('VS_STORY') or ''):gmatch('(%d+)=(%-?%d+)') do w8(0x80061598 + tonumber(i), tonumber(v) % 256) end
settle(); for _ = 1, 600 do if u8(0x800F4C34) == 0 then break end; hold('CIRCLE'); wait(4); hold(); wait(12) end; say('zone', where())
local turn = 0
local function heal() for _, a in ipairs(actors()) do if a.st ~= 0 and a.hp > 0 then local low = a.slot ~= 0 and turn >= kill; w16(a.st + 26, 999); w16(a.st + 24, low and 1 or 999); if a.slot == 0 and os.getenv('VS_STRONG') then w16(a.st + 32, 0); for i = 0, 5 do w16(a.st + 34 + 2 * i, 400) end end; for i = 0, 5 do local l = a.st + 920 + 220 * i; if u16(l + 2) ~= 0 then w16(l + 2, 500); w16(l, 500) end end end end end
local function foe() local m, b, bd = me(); for _, a in ipairs(enemies()) do local e = (a.px - m.px) ^ 2 + (a.pz - m.pz) ^ 2; if not bd or e < bd then b, bd = a, e end end; return b, bd, m end
local function film(n) for i = 1, n do wait(); heal(); if i % step == 0 then shot(string.format('t%02d_%03d', turn, i)) end end end
if u32(me().ptr + 32) == 0 then tap('CIRCLE', 4, 60) end
local start = FRAME
while turn < N and FRAME < start + 6000 do
    heal(); local e, dist, m = foe(); if not e then say('no enemy'); break end
    if dist > 170 * 170 then steer(e.px - m.px, e.pz - m.pz); wait(2) else hold(); wait(2); turn = turn + 1; tap('CIRCLE', 4, 42); tap('CIRCLE', 4, 10); film(200) end
end
hold(); film(60); say('attacks', turn)
