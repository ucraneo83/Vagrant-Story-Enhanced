-- Long fight for data: HP (not part of the physical formula) is pinned at 999, limbs at 500, so nobody dies. Limbs are cycled with the d-pad in the target menu.
local P = (os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/'
dofile(P .. 'nav.lua')
local N = tonumber(os.getenv('VS_HITS') or '40')
local function heal() for _, a in ipairs(actors()) do if a.st ~= 0 and a.hp > 0 then w16(a.st + 26, 999); w16(a.st + 24, 999); for i = 0, 5 do local l = a.st + 920 + 220 * i; if u16(l + 2) ~= 0 then w16(l + 2, 500); w16(l, 500) end end end end end
local function foe() local m, b, bd = me(); for _, a in ipairs(enemies()) do local d = (a.px - m.px) ^ 2 + (a.pz - m.pz) ^ 2; if not bd or d < bd then b, bd = a, d end end; return b, bd, m end
local turn, base = 0, HITS
if u32(me().ptr + 32) == 0 then tap('CIRCLE', 4, 60) end
shot('first')
while HITS_REAL < N and FRAME < 19000 do
    heal(); local e, d, m = foe(); if not e then say('no enemy'); break end
    if d > 170 * 170 then steer(e.px - m.px, e.pz - m.pz); wait(2)
    else
        hold(); wait(2); turn = turn + 1; local before = HITS_REAL
        tap('CIRCLE', 4, 42); for _ = 1, turn % 6 do tap('DOWN', 3, 5); heal() end
        tap('CIRCLE', 4, 10)
        for i = 1, 110 do wait(); heal(); if turn == 2 and i % 40 == 0 then shot() end end
        if HITS_REAL == before then tap('CROSS', 4, 14) end
    end
end
hold(); shot('last'); say('real hits', HITS_REAL, 'all calls', HITS, 'attempts', turn); ram('ram.bin')
