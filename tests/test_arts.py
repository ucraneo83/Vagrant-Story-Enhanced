"""Break Art prices and power on real machine code. usage: test_arts.py RAM ENH_DIR SEED"""
import sys, os, struct, random, re
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import mips, vsram, check_model as cm
ram, enh, R = open(sys.argv[1], 'rb').read(), sys.argv[2], random.Random(int(sys.argv[3])); B = os.path.expanduser('~/vs/rood-reverse/data')
e = bytearray(ram)
for f, a, skip in (('BATTLE/BATTLE.PRG', 0x68800, 0), ('SLUS_010.40', 0x10000, 0x800)):
    n, o = open(f'{enh}/data/{f}', 'rb').read()[skip:], open(f'{B}/{f}', 'rb').read()[skip:]
    for i, x in enumerate(n):
        if i >= len(o) or x != o[i]: e[a + i] = x
cfg = re.sub(r'/\*.*?\*/', '', open(here + '/../psx/enh/config.h').read(), flags=re.S).replace('\\\n', '')
nums = lambda n: [int(x) for x in re.search(rf'#define {n} (.*)', cfg)[1].split(',')]
NEW, OLD, POW = nums('ENH_ART_COSTS'), nums('ENH_ART_STOCK_COSTS'), nums('ENH_ART_POWER'); PCT = nums('ENH_FLOOR_PERCENT')[0]
stock, new = mips.Cpu(ram), mips.Cpu(e); m = cm.Blob(stock.m); mn = cm.Blob(new.m)
acts = vsram.actors(m); ptr = {a['slot']: m.u32(a['ptr'] + 60) for a in acts}; act = {a['slot']: a['ptr'] for a in acts}; foe = max(ptr); T = 0x8004B9DC
def both(a, f, v):
    for c in (stock, new): struct.pack_into(f, c.m, a & 0x1FFFFF, v)
jal = lambda a: 0x80000000 | (struct.unpack_from('<I', new.m, a & 0x1FFFFF)[0] & 0x3FFFFFF) << 2
SITES = (0x80078A44, 0x8008599C, 0x800862E4, 0x80086380, 0x80086718, 0x8008A63C); bad = n = 0
for art in range(40):                                    # prices: every art, HP around every threshold, both sides, every caller
    i, t = 184 + art, art % 4
    assert mn.b[(T + 52 * i + 3) & 0x1FFFFF] == OLD[t], 'shared price changed'
    for slot in (0, foe):
        for hp in {0, 1, 19, 20, 21, 30, 31, 40, 41, 54, 55, 56, 75, 76, 77, 250, 999}:
            for site in SITES:
                upd = int(site == 0x800862E4); s = ptr[slot]; both(s + 24, '<h', hp); both(s + 32, '<H', 7)
                r0 = stock.call(0x8008574C, i, s, upd); h0 = m.r('h', s + 24)[0]; r1 = new.call(jal(site), i, s, upd); h1 = mn.r('h', s + 24)[0]; n += 1
                if slot: ok = (r0, h0) == (r1, h1)
                else: c = NEW[t]; can = hp > c; ok = r1 >> 24 == can and h1 == (hp - c if can and upd else hp) and mn.r('H', s + 32)[0] == 7
                ok &= mn.b[(T + 52 * i + 3) & 0x1FFFFF] == OLD[t]
                if not ok: bad += 1; bad < 4 and print('BAD price', i, 'slot', slot, 'hp', hp, hex(site), hex(r0), hex(r1), h0, h1)
print(f'prices: {n - bad} of {n} correct (Ashley {NEW}, enemies {OLD})')
SRC, TGT = 0x801F0100, 0x801F0200; b2 = k = 0
for q in range(4000):                                    # power: real art records, random stats, first and second strikes
    i = R.choice([1, 22] + list(range(184, 224)) * 2); art = i - 184; hit = R.randint(0, 1) if art >= 0 else 0; src, tgt = (0, foe) if R.random() < .7 else (foe, 0)
    for s in ptr.values():
        both(s + 34, '<H', R.randint(40, 240)); both(s + 32, '<H', R.randint(0, 100)); both(s + 60 + 0x118, '<h', R.randint(0, 50))
        for j in range(7): both(s + 60 + 0x148 + 2 * j, '<h', R.randint(-60, 60))
        for l in range(6):
            for j in range(4): both(s + 920 + 220 * l + 8 + 2 * j, '<h', R.choice((R.randint(-30, 50), 100) if R.random() < .1 else (R.randint(-30, 50),)))
            for j in range(7): both(s + 920 + 220 * l + 16 + 2 * j, '<h', R.choice((R.randint(-30, 60), 100) if R.random() < .1 else (R.randint(-30, 60),)))
    limb = R.randint(0, 5); both(SRC, 'B', src); both(TGT, 'B', tgt); both(TGT + 1, 'B', limb); A = T + 52 * i
    v0, v1 = (mips.sx(c.call(0x80081148, A, SRC, TGT, hit, 0, 0) & 0xFFFF) for c in (stock, new))
    w, = struct.unpack_from('<I', m.b, (A + 20 + 4 * hit) & 0x1FFFFF); sf = w >> 22 & 31; S, X = (vsram.stats(m, ptr[z]) for z in (src, tgt))
    a, d, z = cm.physical(S, X, m.u32(act[src] + 32), m.u32(act[tgt] + 32), limb, w >> 27 & 3, w >> 29 & 7, sf, True); val = a - d
    if src == 0:
        if art >= 0 and hit == 0: a2 = a * (10 + POW[art]) // (10 + sf); val += a2 - a; a = a2
        L = X['l'][limb]
        if L['types'][z['ty']] < 100 and L['aff'][z['af']] < 100: val = max(val, a * PCT // 100)
    want = max(0, val); k += 1; ok = v1 == want and (src == 0 or v0 == v1)
    if not ok: b2 += 1; b2 < 4 and print('BAD power', i, 'hit', hit, 'src', src, 'stock', v0, 'new', v1, 'want', want)
print(f'power: {k - b2} of {k} correct'); sys.exit(bad + b2 > 0)
