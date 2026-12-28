-- Uses sword Break Art number VS_ART (0-3) on the first Bat through the real menu. VS_TWO=1 adds Double Fang's second strike to it.
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local N, T = tonumber(os.getenv('VS_ART')), 0x8004B9DC
for i = 188, 191 do local a = T + 52 * i + 13; w8(a, bit32or(u8(a), 0x80)) end
if os.getenv('VS_TWO') then w32(T + 52 * (188 + N) + 24, u32(T + 52 * 186 + 24)) end
local lastA, lastB, log = nil, nil, {}
local function poll()
    for _, a in ipairs(actors()) do if a.st ~= 0 then
        if a.slot == 0 then if lastA and a.hp ~= lastA then log[#log + 1] = 'Ashley ' .. (a.hp - lastA) end; lastA = a.hp
        else
            if u16(a.st + 26) == 999 and a.hp ~= 999 then log[#log + 1] = 'Bat -' .. (999 - a.hp) end
            w16(a.st + 26, 999); w16(a.st + 24, 999); w16(a.st + 922, 500); w16(a.st + 920, 500)
        end
    end end
end
local function run(n) for _ = 1, n do wait(); poll() end end
local function press(b, after) hold(b); run(4); hold(); run(after) end
local function d() local m, e = me(), enemies()[1]; return math.sqrt((e.px - m.px) ^ 2 + (e.pz - m.pz) ^ 2) end
run(2); if u32(me().ptr + 32) == 0 then press('CIRCLE', 60) end
for try = 1, 5 do
    for _ = 1, 400 do if d() < 150 then break end; local m, e = me(), enemies()[1]; steer(e.px - m.px, e.pz - m.pz); run(2) end
    hold(); run(2); log = {}
    hold('L2'); run(6); hold('L2', 'DOWN'); run(4); hold(); run(70); if try == 1 then shot('menu') end
    for _ = 1, N + 1 do press('DOWN', 14) end   -- the menu ignores the first press
    if try == 1 then shot('row') end
    press('CIRCLE', 70); if try == 1 then shot('target') end; press('CIRCLE', 40); if try == 1 then shot('hit') end; 
    for _ = 1, 60 do run(10); if #log > 0 and table.concat(log):find('Bat') then break end end; run(20)
    say('art', N, 'try', try, 'mode', u8(0x800F196C), table.concat(log, ', '))
    local hit; for _, l in ipairs(log) do hit = hit or l:find('Bat') end
    if hit then break end
    press('CROSS', 30); press('CROSS', 30)
end
shot('end')
