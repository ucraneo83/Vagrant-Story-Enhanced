-- Walks through the first door, sent to VS_DEST = "ZONE:ROOM", and films the scene that starts there: dialogue answered, pictures of VS_WANT = "FROM-TO/STEP ..." (frames in that zone), then the end at VS_END
assert(loadfile((os.getenv('VSE') or os.getenv('HOME') .. '/VagrantStoryEnhanced') .. '/tests/nav.lua'))()
local z1, m1 = os.getenv('VS_DEST'):match('^(%d+):(%d+)$'); z1, m1 = tonumber(z1), tonumber(m1)
local want = {}; for a, b, e in os.getenv('VS_WANT'):gmatch('(%d+)-(%d+)/(%d+)') do want[#want + 1] = { tonumber(a), tonumber(b), tonumber(e) } end
-- VS_LATE: the flags are set when the room is left, not before the walk to the door (some keep the door shut or start something in the first room)
local function flags()
    if os.getenv('VS_STORY') then   -- the story flags of the scene: "INDEX=VALUE ..." (every other one 0; 0 and 1, the difficulty and the cleared game, stay)
        for i = 2, 1023 do w8(0x80061598 + i, 0) end; for i, v in os.getenv('VS_STORY'):gmatch('(%d+)=(%-?%d+)') do w8(0x80061598 + tonumber(i), tonumber(v) % 256) end
    end
end
if not os.getenv('VS_LATE') then flags() end
wait(3); local p = u32(ROOM + 112); w8(p, z1); w8(p + 1, m1); w8(p + 4, 0)
local d = doors()[1]; goto_tile(d.x, d.z); for _ = 1, 900 do wait(1); if u32(ZONE) == z1 then break end end; if os.getenv('VS_LATE') then flags() end; say('zone', where())
-- VS_EVENT_FROM: not before this frame (an event that follows another scene: that scene's story flags, then this)
-- VS_EVENT: an event a trigger starts (story.json `force`: 8192 + n the room's own, else an event file): the room gets a trigger list of one that always holds
local ran, still
local ev, sect, kept = tonumber(os.getenv('VS_EVENT') or '-1'), 0x800F4BAC, nil
local function trigger()
    if ev < 0 or u8(0x800F4C34) ~= 0 or u32(0x800F1A48) ~= 0 or s16(0x800F4BE2) ~= 0 then return end
    local b = 0x8000D000; for i = 0, 31 do w8(b + i, 255) end; w8(b, 32); w8(b + 1, 0)
    local id = ev >= 8192 and 0x8000 + ev - 8192 or ev; w8(b + 32, 0x20); w8(b + 33, id % 256); w8(b + 34, math.floor(id / 256)); w8(b + 35, 255)
    kept = u32(sect); for i = 0, 3 do w8(sect + i, math.floor(b / 256 ^ i) % 256) end; ev = -1; say('trigger set')
end
local started
-- VS_FIRST: the event runs instead of the room's own script, as one the game itself chains to a change of room: while the start is pending (phase 1 or 2) the source becomes the event file
local first = os.getenv('VS_FIRST') and ev or -1
local function instead()
    local ph = u8(0x800F4C34)
    if first >= 0 and (ph == 1 or ph == 2) and s16(0x800F4BE0) ~= 0 then
        w8(0x800F4BE0, 0); w8(0x800F4BE1, 0); w8(0x800F4C52, first % 256); w8(0x800F4C53, math.floor(first / 256)); say('event started', first, 'instead of the room script'); first, ev = -1, -1
    end
end
if os.getenv('VS_EACH') then EACH = assert(loadfile(os.getenv('VS_EACH')))() end
if os.getenv('VS_WATCH') then local q, b = os.getenv('VS_WATCH'):match('^(%w+):(%d+)$'); WATCH = { tonumber(q), tonumber(b) } end
for n = 1, tonumber(os.getenv('VS_END') or '3000') do
    instead(); if n >= tonumber(os.getenv('VS_EVENT_FROM') or (first >= 0 and '150' or '0')) then trigger() end; if kept and u8(0x800F4C34) ~= 0 then for i = 0, 3 do w8(sect + i, math.floor(kept / 256 ^ i) % 256) end; kept = nil; say('event started', s16(0x800F4C52)) end
    for _, w in ipairs(want) do if n >= w[1] and n <= w[2] and n % w[3] == 0 then shot(z1 .. '_' .. n) end end
    if tostring(n) == os.getenv('VS_SAVE') then state('scene.sst'); say('state written'); break end
    if EACH then EACH(n) end   -- VS_EACH: a file that returns a function called every frame
    if WATCH then local t = {}; for i = 0, WATCH[2] - 1 do t[#t + 1] = u8(WATCH[1] + i) end; t = table.concat(t, ' '); if t ~= seen then say('watch', n, t); seen = t end end   -- VS_WATCH = ADDRESS:BYTES, each change
    if u8(0x800F4C34) ~= 0 then ran, still = true, 0 else still = (still or 0) + 1 end   -- VS_STOP: ends when no script has run for so many frames after one did
    if os.getenv('VS_STOP') and ran and still > tonumber(os.getenv('VS_STOP')) then say('scene over', n); break end
    if n % 24 < 4 then hold('CIRCLE') else hold() end; wait(1)
end
