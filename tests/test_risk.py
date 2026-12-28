"""Proves the RISK reduction on real machine code. Long random action sequences go through the call site of both programs.
usage: test_risk.py RAM ENHANCED.PRG SEQUENCES SEED [PERCENT]"""
import sys, os, struct, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mips, vsram, check_model as cm
ram, prg, N, seed = open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read(), int(sys.argv[3]), int(sys.argv[4]); PCT = int(sys.argv[5]) if len(sys.argv) > 5 else 20
orig = open(os.path.expanduser('~/vs/rood-reverse/data/BATTLE/BATTLE.PRG'), 'rb').read(); R = random.Random(seed)
enhram = bytearray(ram)
for i, b in enumerate(prg):
    if i >= len(orig) or b != orig[i]: enhram[0x68800 + i] = b
site = struct.unpack_from('<I', enhram, 0x862E4)[0]; target = 0x80000000 | (site & 0x3FFFFFF) << 2; STOCK = 0x8008574C
stock, enh = mips.Cpu(ram), mips.Cpu(enhram); m = cm.Blob(stock.m)
acts = vsram.actors(m); ptr = {a['slot']: m.u32(a['ptr'] + 60) for a in acts}; foe = max(ptr); D = m.u32(0x800F19CC); ACT = 0x8004B9DC
ids = [1] * 12 + list(range(22, 54)) + [55, 58, 78]           # base attack, chain and defense abilities, spells (Break Art prices: test_arts.py)
bad = calls = ash = 0; tot = [0, 0]
def both(a, f, v):
    for c in (stock, enh): struct.pack_into(f, c.m, a & 0x1FFFFF, v)
carry = 0
for q in range(N):
    for s in ptr.values(): both(s + 32, '<H', 0); both(s + 24, '<h', 900); both(s + 28, '<h', 900); both(s + 60 + 0x10A, 'B', R.randint(1, 6)); both(s + 60 + 0x10F, 'B', R.choice((2, 2, 2, 1, 3)))
    chain = 0; exp = {s: 0 for s in ptr}
    for _ in range(R.randint(1, 25)):
        slot = 0 if R.random() < .8 else foe; s = ptr[slot]; a = R.choice(ids); upd = 0 if R.random() < .15 else 1; chain += 1; both(D + 4, 'B', chain)
        b0 = [struct.unpack_from('<H', c.m, (s + 32) & 0x1FFFFF)[0] for c in (stock, enh)]
        # each program continues from its own RISK; for the comparison the stock one is given the enhanced RISK first
        struct.pack_into('<H', stock.m, (s + 32) & 0x1FFFFF, b0[1])
        r = [stock.call(STOCK, a, s, upd), enh.call(target, a, s, upd)]; calls += 1
        A = [struct.unpack_from('<H', c.m, (s + 32) & 0x1FFFFF)[0] for c in (stock, enh)]
        typ, cost = r[0] >> 16 & 255, r[0] & 0xFFFF; want = A[0]
        if upd and slot == 0 and typ == 2:
            base = m.b[(s + 60 + 0x10A) & 0x1FFFFF] if a == 1 else m.b[(ACT + 52 * a + 3) & 0x1FFFFF]
            carry += base * PCT; sv = carry // 100; carry -= 100 * sv; want = min(100, b0[1] + cost - sv); ash += 1
            if b0[1] + cost <= 100: tot[0] += base; tot[1] += base - sv
        same = all(stock.m[(s + k) & 0x1FFFFF] == enh.m[(s + k) & 0x1FFFFF] for k in list(range(24, 32)) + list(range(60 + 0x110, 60 + 0x114)))
        if A[1] != want or r[0] != r[1] or not same:
            bad += 1
            if bad < 4: print('BAD slot', slot, 'action', a, 'upd', upd, 'chain', chain, 'before', b0, 'after', A, 'want', want, 'ret', r)
print(f'seed {seed}: {calls - bad} of {calls} correct ({ash} RISK payments by Ashley); base RISK {tot[0]} -> {tot[1]} = {100 * (1 - tot[1] / tot[0]):.1f}% less')
sys.exit(bad > 0)
