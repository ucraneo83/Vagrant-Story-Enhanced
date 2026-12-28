-- Aims Fireball at the first Bat: as found, then with INT 125 and fire resistance 70 and 100.
assert(loadfile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'))()
local function run(n) for _ = 1, n do wait(); for _, a in ipairs(actors()) do if a.st ~= 0 then w16(a.st + 26, 999); w16(a.st + 24, 999); w16(a.st + 30, 200); w16(a.st + 28, 200) end end end end
local function press(b, k) hold(b); run(4); hold(); run(k) end
for _, id in ipairs({ 81, 99 }) do w8(0x8004B9DC + 52 * id + 13, bit32or(u8(0x8004B9DC + 52 * id + 13), 0x80)) end; run(3)
if u32(me().ptr + 32) == 0 then press('CIRCLE', 60) end
local want = os.getenv('VS_CASE')
for try = 1, 12 do
    if want ~= 'found' then w16(enemies()[1].st + 936 + 4, tonumber(want)); w16(enemies()[1].st + 38, 125) end
    hold('L2'); run(10)
    if u8(0x800F196C) == 6 then
        hold('L2', 'CIRCLE'); run(4); hold(); run(80)
        if u8(0x800F196C) == 5 then
            shot('menu'); press('CIRCLE', 90)
            if u8(0x800F196C) == 2 then shot('aim')
                local dealt = 0; hold('CIRCLE'); run(4); hold()     -- cast it and read the damage from HP
                for _ = 1, 700 do wait(); local e = enemies()[1]; if e and u16(e.st + 26) == 999 and e.hp < 999 then dealt = 999 - e.hp; break end; for _, x in ipairs(actors()) do if x.st ~= 0 then w16(x.st + 26, 999); w16(x.st + 24, 999) end end end
                say(want, 'Fireball dealt', dealt); say(want, 'aiming with action', u16(u32(0x800F19CC) + 8), 'try', try); break end
        end
        say('state', u8(0x800F196C)); press('CROSS', 50); press('CROSS', 50)
    else hold(); run(25) end
end
