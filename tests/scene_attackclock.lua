-- Normal attacks on the first Bat, one after the other: seconds and drain-clock ticks per attack.
dofile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua')
local T, last, sum, frames, hits = 0x800E8490, nil, 0, 0, 0
local function run(n) for _ = 1, n do wait(); frames = frames + 1; local t = u32(T); if last and t ~= last then sum = sum + (t - last) % 720 end; last = t
    for _, a in ipairs(actors()) do if a.st ~= 0 then if a.slot ~= 0 and u16(a.st + 26) == 999 and a.hp < 999 then hits = hits + 1 end; w16(a.st + 32, 0); w16(a.st + 26, 999); w16(a.st + 24, 999); for i = 0, 5 do local l = a.st + 920 + 220 * i; if u16(l + 2) ~= 0 then w16(l + 2, 500); w16(l, 500) end end end end end end
local function d() local m, e = me(), enemies()[1]; return math.sqrt((e.px - m.px) ^ 2 + (e.pz - m.pz) ^ 2) end
run(2); if u32(me().ptr + 32) == 0 then hold('CIRCLE'); run(4); hold(); run(60) end; sum, frames, hits = 0, 0, 0
for try = 1, 40 do if frames > 3300 then break end
    for _ = 1, 200 do if d() < 150 then break end; local m, e = me(), enemies()[1]; steer(e.px - m.px, e.pz - m.pz); run(2) end
    hold(); run(2); hold('CIRCLE'); run(4); hold(); run(42); hold('CIRCLE'); run(4); hold(); run(90) end
say('hits landed', hits, 'seconds', math.floor(frames / 60), 'ticks', sum, 'seconds per hit', string.format('%.2f', frames / 60 / hits), 'drain seconds per hit', string.format('%.2f', sum / 60 / hits), 'clock runs', string.format('%.0f%%', 100 * sum / frames))
