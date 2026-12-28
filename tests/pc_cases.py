"""Records battle cases with the answers of the PlayStation programs (original and Enhanced, run on their own machine code) for the PC version.
usage (WSL): pc_cases.py RAM ENH_DIR OUT_PREFIX SEED [SCALE]   writes OUT_PREFIX.in (cases) and OUT_PREFIX.want (answers); compared by pc_equal.py"""
import sys, os, struct, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mips, vsram, check_model as cm
ram, enh, out, R = open(sys.argv[1], 'rb').read(), sys.argv[2], sys.argv[3], random.Random(int(sys.argv[4])); K = float(sys.argv[5]) if len(sys.argv) > 5 else 1
B = os.path.expanduser('~/vs/rood-reverse/data'); e = bytearray(ram)
for f, a, skip in (('BATTLE/BATTLE.PRG', 0x68800, 0), ('SLUS_010.40', 0x10000, 0x800)):
    n, o = open(f'{enh}/data/{f}', 'rb').read()[skip:], open(f'{B}/{f}', 'rb').read()[skip:]
    for i, x in enumerate(n):
        if i >= len(o) or x != o[i]: e[a + i] = x
stock, new = mips.Cpu(ram), mips.Cpu(e); m = cm.Blob(stock.m); T, ADJ, SRC, TGT, ACT = 0x8004B9DC, 0x800F1A10, 0x801F0100, 0x801F0200, 0x801F0000; SIZE = 0x958
A = vsram.actors(m); ash = next(a for a in A if a['slot'] == 0); foe = next(a for a in A if a['slot']); P = [(a['ptr'], m.u32(a['ptr'] + 60), a['slot']) for a in (ash, foe)]; D = m.u32(0x800F19CC)
jal = lambda a: 0x80000000 | (struct.unpack_from('<I', new.m, a & 0x1FFFFF)[0] & 0x3FFFFFF) << 2; PAY, WEAR = jal(0x800862E4), jal(0x80084C6C)
base = [bytes(ram[s & 0x1FFFFF:(s & 0x1FFFFF) + SIZE]) for _, s, _ in P]; fi, fw = open(out + '.in', 'wb'), open(out + '.want', 'wb'); count = {}
OFF = [('H', 32), ('h', 24), ('h', 28), ('H', 60 + 0x110), ('H', 60 + 0x114)]
def shuffle():
    S = []
    for b in base:
        s = bytearray(b); w = lambda f, o, v: struct.pack_into('<' + f, s, o, v); aff = lambda: R.choice((0, R.randint(-40, 40), R.randint(-60, 110)))
        w('h', 24, R.choice((0, 1, 19, 20, 21, 25, 26, 30, 31, 40, 41, 55, 56, 75, 76, 250, 900))); w('h', 26, 900); w('h', 28, R.choice((0, 3, 50, 300))); w('H', 32, R.choice((0, R.randint(0, 100))))
        w('H', 34, R.randint(20, 260)); w('H', 38, R.randint(20, 220))
        for o, dp in ((60, 0x114), (468, 0xE0)): w('H', o + dp, R.choice((0, R.randint(0, 60), R.randint(0, 20000))))
        w('H', 60 + 24, R.randint(0, 3)); w('B', 60 + 0x109, R.randint(0, 40)); w('B', 60 + 0x10A, R.randint(1, 6)); w('B', 60 + 0x10E, R.randint(0, 3)); w('B', 60 + 0x10F, R.choice((2, 2, 2, 1, 3))); w('h', 60 + 0x118, R.randint(0, 60)); w('h', 60 + 0x11C, R.randint(0, 30))
        for i in range(7): w('h', 60 + 0x128 + 2 * i, aff()); w('h', 60 + 0x148 + 2 * i, aff())
        for i in range(3): w('B', 60 + 0x78 + 0x30 * i + 0x16, R.choice((0, 0, 3))); w('B', 468 + 0x48 + 0x30 * i + 0x16, R.choice((0, 0, 7)))
        w('h', 468 + 0xE4, R.randint(0, 30))
        for l in range(6):
            q = 920 + 220 * l; w('h', q + 0x54, R.randint(0, 25)); w('H', q + 0x50, R.randint(0, 6000))
            for i in range(4): w('h', q + 8 + 2 * i, R.choice((R.randint(-40, 60), R.randint(-40, 60), 100, 99)))
            for i in range(7): w('h', q + 16 + 2 * i, R.choice((aff(), aff(), 100, 99)))
        w('I', 2376, R.choice((0, 0, 2))); S.append(s)
    return S
def case(kind, mask, S, src, act=1, hit=0, limb=0, option=0, chain=1, amount=0, adj=(0,) * 6, action=None):
    action = action or bytes(m.b[(T + 52 * act) & 0x1FFFFF:((T + 52 * act) & 0x1FFFFF) + 52]); drawn = [R.randint(0, 1), R.randint(0, 1)]
    fi.write(struct.pack('<iiIiiiIii2i6h', kind, mask, act, hit, limb, option, chain, amount, src, *drawn, *adj) + action + bytes(S[0]) + bytes(S[1])); r = []
    for c, orig in ((stock, 1), (new, 0)):
        for (p, s, slot), b, d in zip(P, S, drawn): b = bytearray(b); b[0x957] = slot; c.put(s, bytes(b)); struct.pack_into('<I', c.m, (p + 32) & 0x1FFFFF, d)
        struct.pack_into('<6h', c.m, ADJ & 0x1FFFFF, *adj); struct.pack_into('<I', c.m, (D + 4) & 0x1FFFFF, chain); c.put(ACT, action); c.put(SRC, bytes(68)); c.put(TGT, bytes(68))
        c.m[SRC & 0x1FFFFF] = P[src][2]; c.m[TGT & 0x1FFFFF] = P[1 - src][2]; c.m[(TGT + 1) & 0x1FFFFF] = limb; a, b = P[src][1], P[1 - src][1]
        if kind == 0: v = mips.sx(c.call(0x80081148, ACT, SRC, TGT, hit, 0, option) & 0xFFFF)
        elif kind == 1: v = mips.sx(c.call(0x800819FC, ACT, SRC, TGT, hit, 0) & 0xFFFF)
        elif kind == 2: v = c.call(0x8008574C if orig else PAY, act, a, option)
        else: c.call(0x800802C4 if orig else WEAR, ACT, a, b, amount); v = 0
        g = lambda f, x: struct.unpack_from('<' + f, c.m, x & 0x1FFFFF)[0]
        r = [v] + [g(f, a + o) for f, o in OFF] + [g('H', b + 60 + 0x114), g('H', b + 468 + 0xE0)] + [g('H', b + 920 + 220 * l + 0x50) for l in (0, 1, 2, 3, 5)]; fw.write(struct.pack('<14i', *[mips.sx(x, 32) if x >= 1 << 31 else x for x in r], 0))
    count[kind] = count.get(kind, 0) + 1
ALL = 255; F = 0x80000000 | (struct.unpack_from('<I', e, 0xC6464)[0] & 0x3FFFFFF) << 2; ST, EN, PF, STR = 0x801E0000, 0x801E6000, 0x800F5168, 0x800EA868
def hint():
    """The note of the targeting sphere: stats that are often resisted, any aimed part (-1: the enemy's usual one)"""
    S = shuffle(); aff = lambda: R.choice((0, R.randint(-30, 60), R.randint(-30, 60), 100 if R.random() < .15 else 0)); worn = R.random() < .15
    for s in S:
        w = lambda f, o, v: struct.pack_into('<' + f, s, o, v); w('H', 34, R.randint(60, 220)); w('H', 38, R.randint(60, 220)); w('h', 60 + 0x11C, R.randint(0, 30)); w('H', 32, R.randint(0, 60)); mx = R.randint(1, 20000); w('H', 60 + 0x116, mx); w('H', 60 + 0x114, R.choice((mx, R.randint(0, mx))))
        for j in range(4): s[468 + 0xF0 + j] = R.choice((0, R.randint(0, 20)))
        for j in range(7): w('h', 468 + 0x114 + 2 * j, 0 if worn else R.choice((0, R.randint(-20, 30))))
        for l in range(6):
            p = 920 + 220 * l; w('h', p + 0x58, R.randint(0, 20))
            for j in range(4): w('h', p + 8 + 2 * j, 0 if worn else aff() // 2 if R.random() < .9 else 100); w('H', p + 0x60 + 2 * j, 0 if worn else R.choice((0, R.randint(0, 15))))
            for j in range(7): w('h', p + 16 + 2 * j, 0 if worn else aff()); w('h', p + 0x88 + 2 * j, 0 if worn else R.choice((0, R.randint(-10, 20))))
        if worn: w('H', 60 + 0x116, 10000); w('H', 60 + 0x114, R.randint(0, 3000)); w('H', 34, R.randint(90, 125))
    act = R.choice([1, 1, 188, 190, 185, 22, 81, 99, 106, 118, 126]); src = int(R.random() < .05); limb = R.choice((-1, 0, 1, 2, 3, 4, 5)); eff = 58 if R.random() < .95 else 59; drawn = [int(R.random() < .9), int(R.random() < .9)]
    fi.write(struct.pack('<iiIiiiIii2i6h', 4, ALL, act, 0, 0, limb & 255, 1, eff, src, *drawn, *(0,) * 6) + bytes(52) + bytes(S[0]) + bytes(S[1])); c = new
    for (p, s, slot), b, d in zip(P, S, drawn): b = bytearray(b); b[0x957] = slot; c.put(s, bytes(b)); struct.pack_into('<I', c.m, (p + 32) & 0x1FFFFF, d)
    put = lambda f, a, v: struct.pack_into(f, c.m, a & 0x1FFFFF, v); str_at = lambda a: STR + 2 * struct.unpack_from('<H', c.m, (STR + 2 * a) & 0x1FFFFF)[0]
    c.put(ST + 0x2D, b'\0'); put('<I', ST + 64, EN); put('<I', 0x800EB9B8, ST); put('<H', D + 8, act); c.m[(D + 12) & 0x1FFFFF] = P[src][2]
    c.put(EN, struct.pack('<4hBBbBHHi4B', 0, 0, 0, 0, 5, P[1 - src][2], limb, eff, 123, 100, 0, 1, 2, 0, 1)); put('<I', PF, 123); put('<I', PF + 4, 100)
    for k, i in enumerate((6, 21, 26, 42, 44, 52)): put('<I', PF + 40 + 4 * k, str_at(i))
    c.call(F, ST + 19028, str_at(20)); q = struct.unpack_from('<I', c.m, (PF + 44) & 0x1FFFFF)[0]; text = b''
    if q != str_at(21): x = q + 11 & 0x1FFFFF; text = bytes(c.m[x:c.m.index(0xE7, x)])
    fw.write(bytes(56)); fw.write(struct.pack('<i52s', int(q != str_at(21)), text)); count[4] = count.get(4, 0) + 1; NOTES.add(text)
NOTES = set()
for _ in range(int(1500 * K)):             # any type, affinity and power
    rec = bytearray(52); struct.pack_into('<I', rec, 20, (R.choice((0, 0, R.randint(0, 31))) << 22 | R.randint(0, 3) << 27 | R.randint(0, 7) << 29) & 0xFFFFFFFF); rec[0] = 1
    case(0, ALL, shuffle(), int(R.random() < .25), action=bytes(rec), limb=R.randint(0, 5), option=R.randint(0, 1))
for _ in range(int(1500 * K)):             # the game's own attacks and Break Arts, first and second strikes
    a = R.choice([1, 22] + list(range(184, 224)) * 2); case(0, ALL, shuffle(), int(R.random() < .25), act=a, hit=R.randint(0, 1) if a >= 184 else 0, limb=R.randint(0, 5))
for _ in range(int(1200 * K)): case(1, ALL, shuffle(), int(R.random() < .3), act=R.choice([74, 81, 94, 97, 103, 106, 109, 118, 126]), limb=R.randint(0, 5))
for _ in range(int(2500 * K)): case(2, ALL, shuffle(), int(R.random() < .25), act=R.choice([1] * 12 + list(range(22, 54)) + [55, 58, 78] + list(range(184, 224))), option=int(R.random() < .85), chain=R.randint(1, 25))
for _ in range(int(1500 * K)): case(3, ALL, shuffle(), int(R.random() < .3), act=R.choice([1, 22, 184, 190, 78, 81]), amount=R.choice((0, 1, 2, 3, R.randint(1, 60), R.randint(1, 999))), adj=[R.choice((0, R.randint(1, 80))) for _ in range(6)])
for _ in range(int(1500 * K)): hint()
print('cases', count, 'different notes', len(NOTES), 'bytes', fi.tell())
