-- The prologue as the PlayStation shows it, from New Game on: dialogue answered, pictures of VS_WANT = "ZONE:FROM-TO/STEP ..." (frames since the zone came up)
for _ = 1, 40 do hold("START"); wait(6); hold(); wait(60) if u32(ZONE) == 1 then break end end
local want, last, n = {}, -1, 0
for z, a, b, e in os.getenv('VS_WANT'):gmatch('(%d+):(%d+)-(%d+)/(%d+)') do want[#want + 1] = { tonumber(z), tonumber(a), tonumber(b), tonumber(e) } end
local stop = tonumber(os.getenv('VS_STOPZONE') or '33')
while true do
    local z = u32(ZONE); if z ~= last then say('zone', z, 'after', n); last, n = z, 0 end
    if z == stop then break end
    n = n + 1; for _, w in ipairs(want) do if w[1] == z and n >= w[2] and n <= w[3] and n % w[4] == 0 then shot(z .. '_' .. n) end end
    if os.getenv('VS_SAVE') == z .. ':' .. n then state('scene.sst'); say('state written'); break end   -- VS_SAVE = "ZONE:FRAME": a save state there, then the end
    if FRAME % 24 < 4 then hold('CIRCLE') else hold() end; wait(1)
end
