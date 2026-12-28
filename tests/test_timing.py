"""SAME BUTTON!: random fight states through the game's own input function, stock vs enhanced.
Nothing the game decides may change, and the message must appear exactly when the press would have counted as an attempt with another button before it.
usage: test_timing.py RAM ENHANCED.PRG ENH_ACTION_COST_ADDR [SEED]"""
import sys, os, struct, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mips
ram, prg, COST = open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read(), int(sys.argv[3], 16) | 0x80000000; random.seed(int(sys.argv[4]) if len(sys.argv) > 4 else 1); RENDER = 0x80093E64
orig = open(os.path.expanduser('~/vs/rood-reverse/data/BATTLE/BATTLE.PRG'), 'rb').read(); e = bytearray(ram)
for i, b in enumerate(prg):
    if i >= len(orig) or b != orig[i]: e[0x68800 + i] = b
cpus = mips.Cpu(ram), mips.Cpu(e); st = {}
for c in cpus:
    c.stubs = {0x800BEBF4: lambda s: 1, 0x80096FF0: lambda s: 0, RENDER: lambda s: st['msg'].append(s.r[4]), 0x800A0BE0: lambda s: 0, 0x8008574C: lambda s: st['pay'] << 24, COST: lambda s: st['pay'] << 24}
for i in range(0x80078AB4, 0x800792E4, 4):       # effects, sound, camera are skipped; the check itself (80078828) and the new code run
    w, = struct.unpack_from('<I', ram, i & 0x1FFFFF); t = 0x80000000 | (w & 0x3FFFFFF) << 2
    if w >> 26 == 3 and t != 0x80078828:
        for c in cpus: c.stubs.setdefault(t, lambda s: 0)
D = struct.unpack_from('<I', ram, 0xF19CC)[0]; WIN = 100; ACTOR = 0x801F0000
def press(c, x, prev):
    w = lambda f, a, v: struct.pack_into(f, c.m, a & 0x1FFFFF, v); s3 = D + 2132 + 2124 * (x['ch'] & 3); st.update(msg=[], pay=x['pay'])
    w('<I', D, x['ch']); w('<H', D + 11272, x['t']); w('<H', D + 11274, x['win']); c.put(D + 11266, bytes([0, 0, prev, 0, x['tried'], 0]))
    c.put(s3, bytes(160)); w('<H', s3, x['action']); w('B', s3 + 4, x['src']); w('<I', s3 + 68, x['kind']); w('<H', s3 + 74, x['n']); w('B', s3 + 76, x['dst']); w('<I', s3 + 140, x['kind2'])
    w('<I', 0x800F1928 + 8, ACTOR); w('B', ACTOR + 39, x['dead']); w('<I', 0x8005E1D0, x['pad']); w('<I', 0x8005E24C, 2); c.put(0x80060020 + 12, bytes(x['map']))
    c.call(0x80078AB4); return bytes(c.m[(D + 11266) & 0x1FFFFF:((D + 11266) & 0x1FFFFF) + 6]), list(st['msg'])
bad = n = shown = other = 0; PAD = {1: 0x20, 2: 0x10, 3: 0x80}; one = lambda p, a, b: a if random.random() < p else b
for _ in range(2500):
    b = random.randint(1, 3); src = random.choice((0, 0, 2)); x = dict(ch=random.randint(12, 40), win=one(.9, WIN, 0), t=WIN + random.randint(-12, 14), tried=one(.12, 1, 0), action=random.choice((1, 1, 22, 24, 39, 40, 53, 60)), src=src,
        dst=one(.9, 0 if src else 2, src), kind=one(.05, 1, 0), kind2=one(.05, 1, 0), n=one(.95, 1, 0), dead=one(.08, 0x80, 0), pay=one(.93, 1, 0), pad=one(.9, PAD[b], 0), map=[one(.9, 22 + k, 0) if k < 3 else one(.9, 40 + k, 0) if k < 7 else 0 for k in range(8)])
    prev = one(.6, b, random.randint(0, 3))
    s0, m0 = press(cpus[0], x, prev); s1, m1 = press(cpus[1], x, prev); _, free = press(cpus[0], x, 0)
    want = m0 + [5] if prev == b and not m0 and free else m0; n += 1; shown += 5 in m1; other += bool(m0)
    if s0 != s1 or m1 != want:
        bad += 1
        if bad < 5: print('BAD', x, 'prev', prev, 'state', s0.hex(), s1.hex(), 'msg', m0, m1, 'want', want)
print(f'{n - bad} of {n} presses correct; SAME BUTTON shown {shown}, other messages {other}, silent as before {n - shown - other}')
sys.exit(bad > 0)
