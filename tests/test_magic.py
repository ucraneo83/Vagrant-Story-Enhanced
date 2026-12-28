"""Spell damage of the enhanced build vs stock on real machine code: the minimum applies to Ashley only, never at resistance 100.
usage: test_magic.py RAM ENHANCED.PRG [SEED]"""
import sys, os, struct, random, re
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); import magic as mg, mips, vsram, check_model as cm
ram, prg, R = open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read(), random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
PCT = int(re.search(r'ENH_MAGIC_FLOOR_PERCENT (\d+)', open(here + '/../psx/enh/config.h').read())[1])
orig = open(os.path.expanduser('~/vs/rood-reverse/data/BATTLE/BATTLE.PRG'), 'rb').read(); e = bytearray(ram)
for i, b in enumerate(prg):
    if i >= len(orig) or b != orig[i]: e[0x68800 + i] = b
a, b = mips.Cpu(ram), mips.Cpu(e); m = cm.Blob(a.m); P = [(x['ptr'], m.u32(x['ptr'] + 60), x['slot']) for x in vsram.actors(m)][:2]; T = 0x8004B9DC; bad = 0; N = 2000; cnt = dict(raised=0, enemy_same=0, immune_kept=0, untouched=0)
for _ in range(N):
    ed = [(s + 38, R.randint(20, 220)) for _p, s, _s in P] + [(s + 32, R.randint(0, 100)) for _p, s, _s in P] + [(s + 60 + 0x11C, R.randint(0, 30)) for _p, s, _s in P]
    for _p, s, _s in P:
        ed += [(s + 60 + 0x148 + 2 * j, R.randint(-60, 60)) for j in range(7)]
        for l in range(6): ed += [(s + 928 + 220 * l + 2 * j, R.choice((R.randint(-30, 60), R.randint(-30, 60), 100, 99))) for j in range(4)] + [(s + 936 + 220 * l + 2 * j, R.choice((R.randint(-40, 80), R.randint(-40, 80), 100, 99))) for j in range(7)]
    x, y = P if R.random() < .7 else P[::-1]; act = R.choice([74, 81, 94, 97, 103, 106, 109, 118, 126]); limb = R.randint(0, 5); res = []
    for c in (a, b):
        for k, v in ed: struct.pack_into('<h', c.m, k & 0x1FFFFF, v)
        c.put(0x801F0100, bytes(68)); c.put(0x801F0200, bytes(68)); c.m[0x1F0100] = x[2]; c.m[0x1F0200] = y[2]; c.m[0x1F0201] = limb
        res.append((mips.sx(c.call(0x800819FC, T + 52 * act, 0x801F0100, 0x801F0200, 0, 0) & 0xFFFF), c.r[16:24], c.r[28:31]))
    S, X = mg.stats(m, x[1]), mg.stats(m, y[1]); h = m.u32(T + 52 * act + 20); ty, af, sf = h >> 27 & 3, h >> 29 & 7, h >> 22 & 31
    at, d = mg.magic(S, X, m.u32(x[0] + 32), m.u32(y[0] + 32), limb, ty, af, sf); L = X['l'][limb]; imm = L['aff'][af - 1] >= 100 or ty and L['types'][ty] >= 100; least = at * PCT // 100
    ok = x[2] == 0 and not imm and at - d < least; want = least if ok else max(0, at - d)
    cnt['raised' if ok else 'enemy_same' if x[2] else 'immune_kept' if imm and at - d < least else 'untouched'] += 1
    bad += not (res[1][0] == want and res[1][1:] == res[0][1:] and (ok or res[0][0] == res[1][0]))
print(f'spells: {N - bad} of {N} correct (minimum {PCT}%); {cnt}'); sys.exit(bad > 0)
