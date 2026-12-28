"""The weak-hit hint on real machine code. usage: test_hint.py RAM ENHANCED.PRG SEED"""
import sys, os, struct, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mips, vsram, check_model as cm, magic as mg
ram, prg, R = open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read(), random.Random(int(sys.argv[3]))
orig = open(os.path.expanduser('~/vs/rood-reverse/data/BATTLE/BATTLE.PRG'), 'rb').read(); e = bytearray(ram)
for i, b in enumerate(prg):
    if i >= len(orig) or b != orig[i]: e[0x68800 + i] = b
c = mips.Cpu(e); m = cm.Blob(c.m); F = 0x80000000 | (struct.unpack_from('<I', e, 0xC6464)[0] & 0x3FFFFFF) << 2
acts = vsram.actors(m); ptr = {a['slot']: m.u32(a['ptr'] + 60) for a in acts}; act = {a['slot']: a['ptr'] for a in acts}; foe = max(ptr)
ST, EN, D, T, PF = 0x801E0000, 0x801E6000, m.u32(0x800F19CC), 0x8004B9DC, 0x800F5168; STR = 0x800EA868
def w(f, a, v): struct.pack_into(f, c.m, a & 0x1FFFFF, v)
def text(b):
    o = ''
    for x in b:
        if x in (0, 0xE7) and x == 0xE7: break
        o += '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'[x] if x < 62 else {0x8F: ' ', 0xA1: '/', 0x94: '%', 0xE8: '|', 0x9E: ':'}.get(x, '')
    return o
s16 = lambda a: STR + 2 * struct.unpack_from('<H', c.m, (STR + 2 * a) & 0x1FFFFF)[0]
name = lambda i: text(c.m[s16(i) & 0x1FFFFF:][:12]).rstrip('/'); TY = [None, name(41), name(42), name(43)]; AF = [name(44 + i) for i in range(7)]
bad = n = 0; seen = {}; longest = 0; aff = lambda: R.choice((0, R.randint(-30, 60), R.randint(-30, 60), 100 if R.random() < .15 else 0))
for q in range(1000):
    act_id = R.choice([1, 1, 188, 190, 185, 22, 81, 99, 106, 118, 126]); target = foe if R.random() < .95 else 0; src = 0 if R.random() < .95 else foe
    for s in ptr.values():
        w('<H', s + 34, R.randint(60, 220)); w('<H', s + 38, R.randint(60, 220)); w('<h', s + 60 + 0x11C, R.randint(0, 30)); w('<h', s + 468 + 0xE8, R.choice((0, R.randint(1, 20)))); [w('<h', s + 920 + 220 * l + 0x58, R.randint(0, 20)) for l in range(6)]; w('<H', s + 32, R.randint(0, 60)); mx = R.randint(1, 20000); w('<H', s + 60 + 0x116, mx); w('<H', s + 60 + 0x114, R.choice((mx, R.randint(0, mx))))
        for j in range(7): w('<h', s + 60 + 0x148 + 2 * j, R.randint(-30, 40)); w('<h', s + 468 + 0x114 + 2 * j, R.choice((0, R.randint(-20, 30))))
        for j in range(4): c.m[(s + 468 + 0xF0 + j) & 0x1FFFFF] = R.choice((0, R.randint(0, 20)))
        w('<h', s + 468 + 0xE4, R.choice((0, R.randint(1, 20))))
        for l in range(6):
            p = s + 920 + 220 * l; w('<h', p + 0x54, R.randint(0, 20))
            for j in range(4): w('<h', p + 8 + 2 * j, aff() // 2 if R.random() < .9 else 100); w('<H', p + 0x60 + 2 * j, R.choice((0, R.randint(0, 15))))
            for j in range(7): w('<h', p + 16 + 2 * j, aff()); w('<h', p + 0x88 + 2 * j, R.choice((0, R.randint(-10, 20))))
    if R.random() < .15:        # nothing resisted, weapon badly worn
        for s in ptr.values():
            w('<H', s + 60 + 0x116, 10000); w('<H', s + 60 + 0x114, R.randint(0, 3000)); w('<H', s + 34, R.randint(90, 125))
            for j in range(7): w('<h', s + 468 + 0x114 + 2 * j, 0)
            for l in range(6):
                for j in range(4): w('<h', s + 928 + 220 * l + 2 * j, 0)
                for j in range(7): w('<h', s + 936 + 220 * l + 2 * j, 0)
    for p in act.values(): w('<I', p + 32, int(R.random() < .9))        # weapon drawn
    limb = R.choice((-1, 0, 1, 2, 3, 4, 5)); own = m.b[(ptr[target] + 54) & 0x1FFFFF]; real = own if limb < 0 else limb
    eff = {1: 58, 81: 58}.get(act_id, 58) if R.random() < .95 else 59
    c.put(ST + 0x2D, b'\0'); w('<I', ST + 64, EN); w('<I', 0x800EB9B8, ST); w('<H', D + 8, act_id); c.m[(D + 12) & 0x1FFFFF] = src
    c.put(EN, struct.pack('<4hBBbBHHi4B', 0, 0, 0, 0, 5, target, limb, eff, 123, 100, 0, 1, 2, 0, 1)); w('<I', PF, 123); w('<I', PF + 4, 100)
    for k, i in enumerate((6, 21, 26, 42, 44, 52)): w('<I', PF + 40 + 4 * k, s16(i))
    before = bytes(c.m[0x10000:0x1E0000]); c.call(F, ST + 19028, s16(20)); after = bytes(c.m[0x10000:0x1E0000])
    changed = [0x10000 + i for k in range(0, len(before), 1024) if before[k:k + 1024] != after[k:k + 1024] for i in range(k, k + 1024) if before[i] != after[i]]
    ok_mem = all(0xF5924 <= x < 0xF9800 or 0xF5190 <= x < 0xF51B8 for x in changed); raw_t = bytes(c.m[(ST + 19028) & 0x1FFFFF:][:200]); size = raw_t.index(0xE7) + 1; longest = max(longest, size); t = text(raw_t)
    want = ''; calc = m.u32(T + 52 * act_id + 20) >> 16 & 63
    if src == 0 and eff == 58 and calc in (2, 3, 25) and target and real < 6:
        S, X = mg.stats(m, ptr[0]), mg.stats(m, ptr[target]); h = m.u32(T + 52 * act_id + 20); f = (h >> 27 & 3, h >> 29 & 7, h >> 22 & 31); dr = (m.u32(act[0] + 32), m.u32(act[target] + 32))
        a, d, k = cm.physical(S, X, *dr, real, *f, True) if calc != 3 else (*mg.magic(S, X, *dr, real, *f), dict(ty=f[0], af=f[1] - 1)); ty, af = k['ty'], k['af']; power = [2, 3, 2, 7, 2, 3, 5, 7]; bonus = lambda a: (a * (10 + power[act_id - 184]) // (10 + f[2]) - a) if act_id >= 184 else 0
        raw, at = cm.s16(a - d) + bonus(a), a + bonus(a); L = X['l'][real]
        def cut(X2, S2=S): p, r2 = (cm.physical if calc != 3 else mg.magic)(S2, X2, *dr, real, *f); return cm.s16(p - r2) + bonus(p) - raw
        z = lambda t, i: tuple(min(0, v) if j == i else v for j, v in enumerate(t)); put = lambda **kw: [dict(L, **kw) if j == real else y for j, y in enumerate(X['l'])]
        if raw < at * 10 // 100:
            if L['aff'][af] >= 100: want = 'IMMUNE TO ' + AF[af]
            elif ty and L['types'][ty] >= 100: want = 'IMMUNE TO ' + TY[ty]
            else:
                ga = cut(dict(X, l=put(aff=z(L['aff'], af), aaff=z(L['aaff'], af)), s=dict(X['s'], aff=z(X['s']['aff'], af)))); gt = cut(dict(X, l=put(types=z(L['types'], ty), atypes=z(L['atypes'], ty)), s=dict(X['s'], types=z(X['s']['types'], ty)))) if ty else 0
                gw = cut(X, dict(S, w=dict(S['w'], dp=(S['w']['dp'][1],) * 2))); lim = at * 8 // 100
                want = 'WORN WEAPON' if gw >= lim and gw > ga and gw > gt else 'TOUGH' if ga < lim and gt < lim else 'RESISTS ' + (AF[af] if ga >= gt else TY[ty])
    full = 'BODY HP 123/100%' + ('  ' + want if want else '') if eff else ''; line1 = t.split('|')[0].removeprefix('04'); n += 1; seen[want.split(' ')[0] or 'none'] = seen.get(want.split(' ')[0] or 'none', 0) + 1
    if line1 != full or not ok_mem or size > 100: bad += 1; bad < 5 and print('BAD', act_id, 'src', src, 'limb', limb, repr(t), 'want', repr(full), 'mem', [hex(x) for x in changed if not (0xF5924 <= x < 0xF9800 or 0xF5190 <= x < 0xF51B8)][:4])
print(f'hint: {n - bad} of {n} correct; {seen}; longest text {longest} of 100 bytes; sample: {t}'); sys.exit(bad > 0)
