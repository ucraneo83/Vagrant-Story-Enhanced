"""Proves the damage floor on real machine code: stock and enhanced BATTLE.PRG get the same inputs.
usage: test_floor.py RAM ENHANCED.PRG COUNT SEED [PERCENT]"""
import sys, random, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mips, vsram, check_model as cm
ram, prg = open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read(); N, seed = int(sys.argv[3]), int(sys.argv[4]); PCT = int(sys.argv[5]) if len(sys.argv) > 5 else 10
R = random.Random(seed); stock, enh = mips.Cpu(ram), mips.Cpu(ram)
# only the changed bytes go in, so live data inside the program area stays as dumped
orig = open(os.path.expanduser('~/vs/rood-reverse/data/BATTLE/BATTLE.PRG'), 'rb').read(); changed = 0
for i, b in enumerate(prg):
    if i >= len(orig) or b != orig[i]: enh.m[0x68800 + i] = b; changed += 1
ACT, SRC, TGT = 0x801F0000, 0x801F0100, 0x801F0200
m = cm.Blob(stock.m); acts = vsram.actors(m); ash = next(a for a in acts if a['slot'] == 0); foe = next(a for a in acts if a['slot'])
cnt = dict(raised=0, untouched=0, immune_kept=0, enemy_same=0); bad = 0
def both(a, f, v):
    for c in (stock, enh): struct.pack_into(f, c.m, a & 0x1FFFFF, v)
for t in range(N):
    src, tgt = (foe, ash) if R.random() < .25 else (ash, foe)
    for a in (ash, foe):
        p = m.u32(a['ptr'] + 60); w, s, x = p + 60, p + 468, p + 824; aff = lambda: R.choice((0, R.randint(-40, 40), R.randint(-60, 110)))
        both(p + 32, '<H', R.choice((0, R.randint(0, 100)))); both(p + 34, '<H', R.randint(20, 260))
        both(w + 24, '<H', R.randint(0, 3)); both(w + 0x109, 'B', R.randint(0, 40)); both(w + 0x10E, 'B', R.randint(0, 3)); both(w + 0x118, '<h', R.randint(0, 60))
        for i in range(7): both(w + 0x128 + 2 * i, '<h', aff()); both(w + 0x148 + 2 * i, '<h', aff())
        for i in range(3): both(w + 0x78 + 0x30 * i + 0x16, 'B', R.choice((0, 0, 3))); both(s + 0x48 + 0x30 * i + 0x16, 'B', R.choice((0, 0, 7)))   # gems with the +/-5% effects
        both(s + 0xE4, '<h', R.randint(0, 30))
        for l in range(6):
            q = p + 920 + 220 * l; both(q + 0x54, '<h', R.randint(0, 25))
            for i in range(4): both(q + 8 + 2 * i, '<h', R.choice((R.randint(-40, 60), R.randint(-40, 60), 100, 99)))
            for i in range(7): both(q + 16 + 2 * i, '<h', R.choice((aff(), aff(), 100, 99)))
        both(a['ptr'] + 32, '<I', R.randint(0, 1)); both(p + 2376, '<I', R.choice((0, 0, 2)))
    limb, ty, af, sf = R.randint(0, 5), R.randint(0, 3), R.randint(0, 7), R.choice((0, 0, R.randint(0, 31))); app = R.randint(0, 1)
    for c in (stock, enh):
        c.put(ACT, bytes(52)); c.put(SRC, bytes(68)); c.put(TGT, bytes(68))
    both(ACT + 20, '<I', (sf << 22 | ty << 27 | af << 29) & 0xFFFFFFFF); both(SRC, 'B', src['slot']); both(TGT, 'B', tgt['slot']); both(TGT + 1, 'B', limb)
    v0 = mips.sx(stock.call(0x80081148, ACT, SRC, TGT, 0, 0, app) & 0xFFFF); s_regs = stock.r[16:24], stock.r[28:31]
    v1 = mips.sx(enh.call(0x80081148, ACT, SRC, TGT, 0, 0, app) & 0xFFFF); assert (enh.r[16:24], enh.r[28:31]) == s_regs, 'saved registers damaged'
    S, T = (vsram.stats(m, m.u32(a['ptr'] + 60)) for a in (src, tgt)); sd, td = (m.u32(a['ptr'] + 32) for a in (src, tgt))
    atk, dfn, k = cm.physical(S, T, sd, td, limb, ty, af, sf, True); L = T['l'][limb]; raw = atk - dfn
    immune = L['types'][k['ty']] >= 100 or L['aff'][k['af']] >= 100; least = cm.q(atk * PCT, 100)
    applies = src is ash and not immune and raw < least
    val = least if applies else raw
    sp, tp = m.u32(src['ptr'] + 60), m.u32(tgt['ptr'] + 60)
    g = 100 + (5 if any(m.b[(sp + 60 + 0x78 + 0x30 * i + 0x16) & 0x1FFFFF] == 3 for i in range(3)) else 0) - (5 if any(m.b[(tp + 468 + 0x48 + 0x30 * i + 0x16) & 0x1FFFFF] == 7 for i in range(3)) else 0)
    want = max(0, cm.s16(cm.q(cm.s16(val) * g, 100)))
    if app and S['status'] & 2: want = cm.q(want, 2)
    cnt['raised' if applies else 'enemy_same' if src is foe else 'immune_kept' if immune and raw < least else 'untouched'] += 1
    ok = v1 == want and (applies or v1 == v0) and v1 >= v0
    if not ok:
        bad += 1
        if bad < 4: print('BAD', t, 'stock', v0, 'enh', v1, 'want', want, 'atk', atk, 'def', dfn, 'immune', immune, 'src', src['slot'], k)
print(f'seed {seed}: {N - bad} of {N} correct; {cnt}; {changed} bytes changed')
sys.exit(bad > 0)
