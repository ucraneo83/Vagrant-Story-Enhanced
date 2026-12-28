"""Random stats into the game's own getPhysicalAttackDamage vs the documented model. usage: fuzz_damage.py RAM COUNT SEED"""
import sys, random, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mips, vsram, check_model as cm
ram, N, seed = open(sys.argv[1], 'rb').read(), int(sys.argv[2]), int(sys.argv[3]); R = random.Random(seed)
c = mips.Cpu(ram); m = cm.Blob(c.m); acts = vsram.actors(m); src = next(a for a in acts if a['slot'] == 0); tgt = next(a for a in acts if a['slot'])
mid = []; c.stubs[0x8007FE5C] = lambda s: (mid.append(mips.sx(s.r[5] & 0xFFFF)), s.r[5])[1]     # gem step passes the value through
ACT, SRC, TGT = 0x801F0000, 0x801F0100, 0x801F0200
def h(a, v): struct.pack_into('<h', c.m, a & 0x1FFFFF, v)
def H(a, v): struct.pack_into('<H', c.m, a & 0x1FFFFF, v)
def B(a, v): c.m[a & 0x1FFFFF] = v & 255
bad = zero = 0
for t in range(N):
    for a in (src, tgt):
        p = m.u32(a['ptr'] + 60); aff = lambda: R.choice((0, R.randint(-40, 40), R.randint(-100, 100)))
        H(p + 24 + 8, R.choice((0, R.randint(0, 100)))); H(p + 34, R.randint(20, 220))
        c.m[(p + 0x37) & 0x1FFFFF] = c.m[(p + 0x37) & 0x1FFFFF] & 0xF8 | R.randint(0, 5)
        w, s, x = p + 60, p + 468, p + 824
        H(w + 24, R.randint(0, 3)); B(w + 28, R.randint(0, 10)); B(w + 0x109, R.randint(0, 40)); B(w + 0x10E, R.randint(0, 3)); h(w + 0x118, R.randint(0, 60))
        for o in (w + 0x110, w + 0x114, s + 0xDC, s + 0xE0):
            mx = R.choice((0, R.randint(1, 20000))); H(o + 2, mx); H(o, R.randint(0, mx))
        for i in range(7): h(w + 0x128 + 2 * i, aff()); h(w + 0x148 + 2 * i, aff()); h(s + 0xF4 + 2 * i, aff()); h(s + 0x114 + 2 * i, aff()); h(x + 0x40 + 2 * i, aff()); h(x + 0x50 + 2 * i, aff())
        h(s + 0xE4, R.randint(0, 30)); h(x + 0x30, R.randint(0, 10))
        for i in range(4): B(s + 0xF0 + i, R.randint(0, 30)); h(x + 0x38 + 2 * i, R.randint(-10, 20))
        for l in range(6):
            q = p + 920 + 220 * l; mx = R.choice((0, R.randint(1, 9000))); H(q + 0x52, mx); H(q + 0x50, R.randint(0, mx)); h(q + 0x54, R.randint(0, 25))
            for i in range(4): h(q + 8 + 2 * i, R.randint(-40, 60)); h(q + 0x60 + 2 * i, R.randint(0, 20))
            for i in range(7): h(q + 16 + 2 * i, aff()); h(q + 0x68 + 2 * i, aff()); h(q + 0x88 + 2 * i, aff())
        struct.pack_into('<I', c.m, (a['ptr'] + 32) & 0x1FFFFF, R.randint(0, 1))
    limb, ty, af, sf = R.randint(0, 5), R.randint(0, 3), R.randint(0, 7), R.choice((0, 0, R.randint(0, 31)))
    c.put(ACT, bytes(52)); struct.pack_into('<I', c.m, ACT + 20 & 0x1FFFFF, sf << 22 | ty << 27 | af << 29)
    c.put(SRC, bytes(68)); c.put(TGT, bytes(68)); B(SRC, src['slot']); B(TGT, tgt['slot']); B(TGT + 1, limb); mid.clear()
    res = mips.sx(c.call(0x80081148, ACT, SRC, TGT, 0, 0, 0) & 0xFFFF)
    S, T = (vsram.stats(m, m.u32(a['ptr'] + 60)) for a in (src, tgt)); sd, td = (m.u32(a['ptr'] + 32) for a in (src, tgt))
    a, d = cm.physical(S, T, sd, td, limb, ty, af, sf); g = mid[0] if mid else None; zero += a <= d
    if cm.s16(a - d) != g or res != max(0, g):
        bad += 1
        if bad < 4: print('MISMATCH case', t, 'model', a, d, a - d, 'game', g, res, 'type', ty, 'aff', af, 'sf', sf, 'limb', limb, cm.physical(S, T, sd, td, limb, ty, af, sf, True)[2])
print(f'seed {seed}: {N - bad} of {N} random cases match ({zero} with attack <= defense), {c.n} instructions')
