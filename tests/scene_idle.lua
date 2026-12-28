-- The PlayStation's title left alone: its idle scenes, zone by zone. Pictures of VS_WANT = "ZONE:FROM-TO/STEP ..." (frames since the zone came up); ends when zone VS_STOPZONE comes up (never: VS_FRAMES). VS_SAVES = "ZONE:FRAME ...": save states there
local want, last, n = {}, -1, 0; FROM = tonumber(os.getenv('VS_FROM') or '0')   -- VS_FROM: the frame count to start with (from a save state)
for z, a, b, e in (os.getenv('VS_WANT') or ''):gmatch('(%d+):(%d+)-(%d+)/(%d+)') do want[#want + 1] = { tonumber(z), tonumber(a), tonumber(b), tonumber(e) } end
local stop = tonumber(os.getenv('VS_STOPZONE') or '-1')
while true do
    local z = u32(ZONE); if z ~= last then say('zone', z, 'after', n); last, n = z, FROM or 0; FROM = nil end
    if z == stop then break end
    n = n + 1; for _, w in ipairs(want) do if w[1] == z and n >= w[2] and n <= w[3] and n % w[4] == 0 then shot(z .. '_' .. n) end end
    for a, b in (os.getenv('VS_SAVES') or ''):gmatch('(%d+):(%d+)') do if tonumber(a) == z and tonumber(b) == n then state('idle' .. a .. '_' .. b .. '.sst'); say('state', a, b) end end
    wait(1)
end
