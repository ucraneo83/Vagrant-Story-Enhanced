"""Weapon wear on real machine code. usage: test_wear.py RAM ENHANCED.PRG SEED [PERCENT]"""
import sys, os, struct, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mips, vsram, check_model as cm
ram, prg, R = open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read(), random.Random(int(sys.argv[3])); PCT = int(sys.argv[4]) if len(sys.argv) > 4 else 25
orig = open(os.path.expanduser('~/vs/rood-reverse/data/BATTLE/BATTLE.PRG'), 'rb').read(); e = bytearray(ram)
for i, b in enumerate(prg):
    if i >= len(orig) or b != orig[i]: e[0x68800 + i] = b
target = 0x80000000 | (struct.unpack_from('<I', e, 0x84C6C)[0] & 0x3FFFFFF) << 2
stock, new = mips.Cpu(ram), mips.Cpu(e); m = cm.Blob(stock.m); T = 0x8004B9DC; ADJ = None
ptr = {a['slot']: m.u32(a['ptr'] + 60) for a in vsram.actors(m)}; foe = max(ptr); bad = n = 0; carry = 0; tot = [0, 0]
ADJ = 0x800F1A10   # armorDpAdjustmentAmounts
def both(a, f, v):
    for c in (stock, new): struct.pack_into(f, c.m, a & 0x1FFFFF, v)
for q in range(6000):
    src, tgt = (0, foe) if R.random() < .7 else (foe, 0); act = R.choice([1, 22, 184, 190, 78, 81]); amt = R.choice((0, 1, 2, 3, R.randint(1, 60), R.randint(1, 999)))
    dp = R.choice((0, R.randint(0, 60), R.randint(0, 20000)))
    for s in ptr.values():
        both(s + 60 + 0x114, '<H', dp); both(s + 468 + 0xE0, '<H', R.randint(0, 9000))
        for l in range(6): both(s + 920 + 220 * l + 0x50, '<H', R.randint(0, 6000))
    for i in range(6): both(ADJ + 2 * i, '<h', R.choice((0, R.randint(1, 80))))
    spell = m.b[(T + 52 * act + 2) & 0x1FFFFF] >> 1 & 7 == 1
    for c, f in ((stock, 0x800802C4), (new, target)): c.call(f, T + 52 * act, ptr[src], ptr[tgt], amt)
    g = lambda c, s, o: struct.unpack_from('<H', c.m, (ptr[s] + o) & 0x1FFFFF)[0]
    want = g(stock, src, 60 + 0x114)
    if src == 0 and not spell and amt > 0: carry += amt * PCT; sv = carry // 100; carry -= 100 * sv; want = max(0, dp - amt + sv)
    if src == 0 and not spell and dp > amt: tot[0] += amt; tot[1] += dp - g(new, 0, 60 + 0x114)
    offs = [468 + 0xE0] + [920 + 220 * l + 0x50 for l in range(6)]; n += 1
    ok = g(new, src, 60 + 0x114) == want and g(new, tgt, 60 + 0x114) == g(stock, tgt, 60 + 0x114) and all(g(new, s, o) == g(stock, s, o) for s in ptr for o in offs)
    if not ok: bad += 1; bad < 4 and print('BAD', src, act, amt, dp, g(new, src, 60 + 0x114), want)
print(f'wear: {n - bad} of {n} correct; Ashley weapon wear {tot[0]} -> {tot[1]} = {100 - 100 * tot[1] / tot[0]:.1f}% less'); sys.exit(bad > 0)
