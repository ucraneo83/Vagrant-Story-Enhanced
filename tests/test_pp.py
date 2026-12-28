"""Phantom Point drain: the game's own once-per-tick function for all actors, stock vs enhanced. Only Ashley's PP may differ.
usage: test_pp.py RAM ENH_DIR|BATTLE.PRG SEED [PERCENT]"""
import sys, os, struct, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mips, vsram, check_model as cm
f = sys.argv[2] + '/BATTLE.PRG' if os.path.isdir(sys.argv[2]) else sys.argv[2]; R = random.Random(int(sys.argv[3])); CUT = int(sys.argv[4]) if len(sys.argv) > 4 else 50
ram, prg = open(sys.argv[1], 'rb').read(), open(f, 'rb').read(); orig = open(os.path.expanduser('~/vs/rood-reverse/data/BATTLE/BATTLE.PRG'), 'rb').read(); e = bytearray(ram)
for i, b in enumerate(prg):
    if i >= len(orig) or b != orig[i]: e[0x68800 + i] = b
cpus = mips.Cpu(ram), mips.Cpu(e); m = cm.Blob(cpus[0].m)
for c in cpus:
    for i in range(0x80088554, 0x80088B6C, 4):           # events, status effects, timer are skipped
        w, = struct.unpack_from('<I', ram, i & 0x1FFFFF)
        if w >> 26 == 3: c.stubs[0x80000000 | (w & 0x3FFFFFF) << 2] = lambda s: 0
    c.stubs[0x800A0BE0] = lambda s: 1
act = {a['slot']: a['ptr'] for a in vsram.actors(m)}; stat = {k: m.u32(p + 60) for k, p in act.items()}; SIZE = 2392; TICK, LIMB = 0x800E8490, 0x800E8494; WP, SP = 332, 688
def w(c, a, fmt, v): struct.pack_into(fmt, c.m, a & 0x1FFFFF, v)
def g(c, a): return struct.unpack_from('<H', c.m, a & 0x1FFFFF)[0]
bad = n = due = 0; lost = {'Ashley stock': 0, 'Ashley now': 0, 'enemies stock': 0, 'enemies now': 0}; carry = 0
for q in range(250):
    vpf = R.choice((2, 2, 4)); drawn = {k: R.random() < .75 for k in act}; pp = {k: (R.choice((0, 1, 2, R.randint(3, 400))), R.choice((0, 1, R.randint(2, 300)))) for k in act}; t0 = R.randrange(0, 180) * 4
    for c in cpus:
        w(c, TICK, '<i', t0); w(c, LIMB, '<i', 0); w(c, 0x8005E24C, '<I', vpf)
        for k in act:
            w(c, act[k] + 32, '<I', R.randrange(0, 1) * 2 + drawn[k]); w(c, act[k] + 39, 'B', 0); s = stat[k]; w(c, s + 24, '<h', 200); w(c, s + 26, '<h', 250); w(c, s + 32, '<H', 90); w(c, s + WP, '<H', pp[k][0]); w(c, s + SP, '<H', pp[k][1])
    want = list(pp[0]); t = t0
    for _ in range(R.randint(60, 420)):
        near = min((180 - t % 180) % 180, 180)                       # skip ticks where nothing can happen, to keep the test short
        for c in cpus: w(c, TICK, '<i', t); c.call(0x80088554)
        if t % 180 == 0 and drawn[0]:
            due += 1; carry += 100 - CUT
            if carry >= 100: carry -= 100; want = [max(0, v - 1) for v in want]
        t = (t + vpf) % 720
        nxt = g(cpus[0], TICK) | g(cpus[0], TICK + 2) << 16; assert nxt == t, (nxt, t)
        if t % 30: t = (t // 30 * 30 + 30) % 720 if (30 - t % 30) % vpf == 0 else t
    a, b = cpus; n += 1; ok = [g(b, stat[0] + WP), g(b, stat[0] + SP)] == want
    for k in act:
        x = bytearray(a.m[stat[k] & 0x1FFFFF:(stat[k] & 0x1FFFFF) + SIZE]); y = bytearray(b.m[stat[k] & 0x1FFFFF:(stat[k] & 0x1FFFFF) + SIZE])
        nm = 'Ashley' if k == 0 else 'enemies'; lost[nm + ' stock'] += pp[k][0] - g(a, stat[k] + WP); lost[nm + ' now'] += pp[k][0] - g(b, stat[k] + WP)
        if k == 0:
            for o in (WP, WP + 1, SP, SP + 1): x[o] = y[o] = 0
        ok &= x == y
    if not ok: bad += 1; bad < 4 and print('BAD', q, drawn, pp, want, g(b, stat[0] + WP), g(b, stat[0] + SP))
print(f'pp: {n - bad} of {n} fights correct, {due} drains due; weapon PP lost', lost); sys.exit(bad > 0)
