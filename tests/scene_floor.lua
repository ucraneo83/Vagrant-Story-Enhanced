-- Real attacks on the first Bat with its physical resistance forced to 0 (as found), 90 and 100. Damage is read from HP.
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
say('code at hook', string.format('%08x', u32(0x8008187c)))
local PHASE, want = { { 'normal', nil }, { 'resist90', 90 }, { 'immune100', 100 } }, tonumber(os.getenv('VS_HITS') or '6')
local only = os.getenv('VS_PHASE'); if only then PHASE = { PHASE[tonumber(only)] } end   -- run one phase per process
local got, orig, ph = {}, nil, 1; for _, p in ipairs(PHASE) do got[p[1]] = {} end
local mine = {}
local function poll()        -- once per frame: log HP drops, then pin HP
    for _, a in ipairs(actors()) do
        if a.st ~= 0 and a.hp >= 0 then
            local max = u16(a.st + 26)
            if max == 999 and a.hp < 999 then local t = a.slot == 0 and mine or got[PHASE[ph][1]]; t[#t + 1] = 999 - a.hp; say(PHASE[ph][1], a.slot == 0 and 'Ashley takes' or 'bat takes', 999 - a.hp) end
            w16(a.st + 26, 999); w16(a.st + 24, 999)
            for i = 0, 5 do local l = a.st + 920 + 220 * i; if u16(l + 2) ~= 0 then w16(l + 2, 500); w16(l, 500) end end
            if a.slot ~= 0 then
                orig = orig or s16(a.st + 936); w16(a.st + 936, PHASE[ph][2] or orig % 65536)
            end
        end
    end
end
local function run(n) for _ = 1, n do wait(); poll() end end
local function press(b, n, after) hold(b); run(n); hold(); run(after) end
if u32(me().ptr + 32) == 0 then press('CIRCLE', 4, 60) end
while ph <= #PHASE and FRAME < 14000 do
    local m, b, bd = me(); for _, a in ipairs(enemies()) do local d = (a.px - m.px) ^ 2 + (a.pz - m.pz) ^ 2; if not bd or d < bd then b, bd = a, d end end
    if not b then say('enemy gone'); break end
    if bd > 170 * 170 then steer(b.px - m.px, b.pz - m.pz); run(2)
    else
        hold(); run(2); local n0 = #got[PHASE[ph][1]]
        press('CIRCLE', 4, 42); press('CIRCLE', 4, 60); if #got[PHASE[ph][1]] == 1 and n0 == 0 then shot(PHASE[ph][1]) end; run(50)
        if #got[PHASE[ph][1]] == n0 then press('CROSS', 4, 14) end
    end
    if #got[PHASE[ph][1]] >= want then say(PHASE[ph][1], 'damage', table.concat(got[PHASE[ph][1]], ' ')); ph = ph + 1; run(2) end
end
hold(); for i = ph, #PHASE do say(PHASE[i][1], 'INCOMPLETE', table.concat(got[PHASE[i][1]], ' ')) end
say('bat -> Ashley damage', table.concat(mine, ' ')); shot('end')
