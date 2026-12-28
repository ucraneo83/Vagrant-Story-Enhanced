dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
describe()
local seen = {}
for step = 1, 8 do
    local z, m = where(); seen[z .. ':' .. m] = true
    if #enemies() > 0 then
        say('ENEMY FOUND', #enemies()); wait(60); shot('enemy'); state('enemy.sst'); ram('ram.bin'); return
    end
    local went
    for _, d in ipairs(doors()) do
        if not went and not seen[d.znd .. ':' .. d.mpd] then
            local r = goto_tile(d.x, d.z); say('door', d.znd, d.mpd, '->', r, 'now', where())
            if r == 'room' or r == 'ok' then for _ = 1, 400 do wait(); local z2, m2 = where(); if z2 ~= z or m2 ~= m then went = true; break end end end
        end
    end
    if not went then say('no way on'); shot('end'); ram('ram.bin'); return end
    settle(); describe(); shot('room')
end
ram('ram.bin'); state('enemy.sst')
