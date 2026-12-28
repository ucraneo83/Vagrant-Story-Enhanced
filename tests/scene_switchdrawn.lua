-- Weapon drawn, enemy attacking: R1 and L1 in turn. A miss is only accepted if the ring did not open at all (Ashley busy or being hit).
run(5); give(2, 1, 1, 1); press('CIRCLE', 90); local function slot() local a = me(); return u8(a.st + 60 + 0x10D) end
local ok, closed, wrong = { R1 = 0, L1 = 0 }, { R1 = 0, L1 = 0 }, 0
for k = 1, 24 do local b, was, open = k % 2 == 1 and 'R1' or 'L1', slot(), false
    hold('L2'); for _ = 1, 20 do run(1); open = open or u8(0x800F196C) == 6 end; hold('L2', b); run(4); hold('L2'); for _ = 1, 12 do run(1); open = open or u8(0x800F196C) == 6 end; hold()
    local n = 0; repeat run(1); n = n + 1 until (u8(0x800F196C) ~= 6 and n > 2) or n > 600; run(37)
    if slot() ~= was then ok[b] = ok[b] + 1 elseif not open then closed[b] = closed[b] + 1 else wrong = wrong + 1; say('MISS with the ring open', k, b) end end
say('switched R1', ok.R1, 'L1', ok.L1, 'ring did not open R1', closed.R1, 'L1', closed.L1, 'missed with ring open', wrong)
