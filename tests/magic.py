"""Magic damage: model, proof on the game's code, survey. usage: magic.py RAM DATA_DIR LBAS_H [FLOOR%]"""
import sys, os, io, struct, random, contextlib, collections
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); import vsram, check_model as cm, mips
q = cm.q; s16 = cm.s16
_st = vsram.stats
def stats(m, p):          # the INT side of the same records
    d = _st(m, p); d['w']['int'] = m.r('h', p + 60 + 0x11C)[0]; d['a']['int'] = m.r('h', p + 824 + 0x32)[0]; d['s']['int'] = m.r('h', p + 468 + 0xE8)[0]
    for i in range(6): d['l'][i]['int'] = m.r('h', p + 920 + 220 * i + 0x58)[0]
    return d
def magic(S, T, sd, td, limb, ty, haff, sf):
    w, L, sh, af = S['w'], T['l'][limb], T['s'], haff - 1; val = S['int']; wd = 0
    if sd & 1:
        val += w['int']; wd = w['aff'][af]
        if w['dp'][1]: wd -= q((w['dp'][1] - w['dp'][0]) * 100, w['dp'][1])
        if w['pp'][1]: wd += q(w['pp'][0] * 100, w['pp'][1])
    val += S['a']['int']; wd = q(s16(wd + S['a']['types'][ty] + S['a']['aff'][af]), 4) + 100
    body = 100 + (L['types'][ty] if ty else 0) + L['aff'][af]; arm = 100 + (L['atypes'][ty] if ty else 0) + L['aaff'][af]
    if L['dp'][1]: arm -= q(q((L['dp'][1] - L['dp'][0]) * 100, L['dp'][1]), 4)
    ss, sf2 = 0, 100
    if td & 1:
        ss = sh['int']; sf2 += (sh['types'][ty] if ty else 0) + sh['aff'][af]
        if sh['dp'][1]: sf2 -= q(q((sh['dp'][1] - sh['dp'][0]) * 100, sh['dp'][1]), 4)
        if sh['pp'][1]: sf2 += q(q(sh['pp'][0] * 100, sh['pp'][1]), 4)
    body += T['a']['types'][ty] + T['a']['aff'][af]
    atk = q(q(val * wd, 100) * (sf * 10 + 100), 100)
    return atk, q((T['int'] + T['a']['int'] - 20) * body + ss * sf2 + L['int'] * arm, (T['risk'] >> 1) + 100)
def same_as_stock(ram, prg, n=1500):
    """enhanced program with the magic floor off: spell damage must equal stock, registers included"""
    orig = open(os.path.expanduser('~/vs/rood-reverse/data/BATTLE/BATTLE.PRG'), 'rb').read(); e = bytearray(ram)
    for i, b in enumerate(prg):
        if i >= len(orig) or b != orig[i]: e[0x68800 + i] = b
    R = random.Random(9); a, b = mips.Cpu(ram), mips.Cpu(e); m = cm.Blob(a.m); P = [(x['ptr'], m.u32(x['ptr'] + 60), x['slot']) for x in vsram.actors(m)][:2]; bad = 0
    for _ in range(n):
        ed = [(s + o, R.randint(-60, 100)) for _p, s, _s in P for l in range(6) for o in (920 + 220 * l + 8 + 2 * R.randint(0, 3), 920 + 220 * l + 16 + 2 * R.randint(0, 6))] + [(s + 38, R.randint(20, 220)) for _p, s, _s in P]
        x, y = P if R.random() < .7 else P[::-1]; act = R.choice([74, 81, 94, 97, 106, 109, 118, 126]); res = []
        limb = R.randint(0, 5)
        for c in (a, b):
            for k, v in ed: struct.pack_into('<h', c.m, k & 0x1FFFFF, v)
            c.put(0x801F0100, bytes(68)); c.put(0x801F0200, bytes(68)); c.m[0x1F0100] = x[2]; c.m[0x1F0200] = y[2]; c.m[0x1F0201] = limb
            res.append((mips.sx(c.call(0x800819FC, 0x8004B9DC + 52 * act, 0x801F0100, 0x801F0200, 0, 0) & 0xFFFF), c.r[16:24], c.r[28:31]))
        bad += res[0] != res[1]
    return n - bad, n
def proof(ram, n=2000, addr=0x800819FC):
    R = random.Random(3); c = mips.Cpu(ram); m = cm.Blob(c.m); mid = []; c.stubs[0x8007FE5C] = lambda s: (mid.append(mips.sx(s.r[5] & 0xFFFF)), s.r[5])[1]
    acts = vsram.actors(m); P = [(a['ptr'], m.u32(a['ptr'] + 60), a['slot']) for a in acts]; src, tgt = P[0], P[1]; bad = 0
    w = lambda f, a, v: struct.pack_into(f, c.m, a & 0x1FFFFF, v)
    for _ in range(n):
        aff = lambda: R.choice((0, R.randint(-40, 60), R.randint(-90, 100)))
        for p, s, _s in (src, tgt):
            w('<H', s + 38, R.randint(20, 230)); w('<H', s + 32, R.randint(0, 100)); w('<h', s + 60 + 0x11C, R.randint(-10, 60)); w('<h', s + 468 + 0xE8, R.randint(0, 40)); w('<h', s + 824 + 0x32, R.randint(-5, 15)); w('<I', p + 32, R.randint(0, 1))
            for o in (60 + 0x110, 60 + 0x114, 468 + 0xDC, 468 + 0xE0): mx = R.choice((0, R.randint(1, 20000))); w('<H', s + o + 2, mx); w('<H', s + o, R.randint(0, mx))
            for j in range(7): w('<h', s + 60 + 0x148 + 2 * j, aff()); w('<h', s + 468 + 0x114 + 2 * j, aff()); w('<h', s + 824 + 0x50 + 2 * j, aff() // 3)
            for j in range(4): c.m[(s + 468 + 0xF0 + j) & 0x1FFFFF] = R.randint(0, 20); w('<h', s + 824 + 0x38 + 2 * j, R.randint(-9, 9))
            for l in range(6):
                k = s + 920 + 220 * l; w('<h', k + 0x58, R.randint(0, 40)); mx = R.choice((0, R.randint(1, 9000))); w('<H', k + 0x52, mx); w('<H', k + 0x50, R.randint(0, mx))
                for j in range(4): w('<h', k + 8 + 2 * j, R.randint(-30, 60)); w('<h', k + 0x60 + 2 * j, R.randint(0, 15))
                for j in range(7): w('<h', k + 16 + 2 * j, aff()); w('<h', k + 0x88 + 2 * j, aff())
        limb, ty, af, sf = R.randint(0, 5), R.randint(0, 3), R.randint(1, 7), R.choice((0, 1, 4)); A, X, Y = 0x801F0000, 0x801F0100, 0x801F0200
        c.put(A, bytes(52)); w('<I', A + 20, sf << 22 | ty << 27 | (af << 29) & 0xFFFFFFFF); c.put(X, bytes(68)); c.put(Y, bytes(68)); c.m[Y & 0x1FFFFF] = tgt[2]; c.m[(Y + 1) & 0x1FFFFF] = limb; mid.clear(); c.call(addr, A, X, Y, 0, 0)
        a, d = magic(stats(m, src[1]), stats(m, tgt[1]), m.u32(src[0] + 32), m.u32(tgt[0] + 32), limb, ty, af, sf); bad += s16(a - d) != mid[0]
    return n - bad, n
if __name__ == '__main__':
    vsram.stats = stats; FL = int(sys.argv[4]) if len(sys.argv) > 4 else 0; args = sys.argv[1:4]; ram = open(args[0], 'rb').read()
    print('model equals the game in %d of %d random cases' % proof(ram)); sys.argv = ['x'] + args + ['/dev/null']; g = {'__name__': 'x', '__file__': here + '/survey.py'}
    with contextlib.redirect_stdout(io.StringIO()): exec(open(here + '/survey.py').read(), g)
    E, spawn, A, zw = (g[k] for k in ('E', 'spawn', 'A', 'zw')); AF = 'phys air fire earth water light dark'.split()
    import statistics as stt
    print('enemy INT median', stt.median(e['int'] for k, e in E.items() for _ in range(spawn[k])), 'STR median', stt.median(e['str'] for k, e in E.items() for _ in range(spawn[k])), '| weapon INT', sorted(collections.Counter(w['int'] for k, e in E.items() for w in [e['w']] if w['blade']).items())[-6:])
    def run(I, ty, af, sf, best, light=False):
        n = z = dm = 0
        for (zn, i), e in E.items():
            for w in zw(zn):
                L = [k for k in range(6) if e['l'][k]['hp'][1] > 0]; S = dict(A, int=I, w=w); r = []
                for k in L: a, d = magic(S, e, 1, 1, k, ty, af, sf); im = e['l'][k]['aff'][af - 1] >= 100 or ty and e['l'][k]['types'][ty] >= 100; v = a - d; r.append((max(v, a * FL // 100) if FL and not im else v, v))
                if not r: continue
                if best: r = [max(r)]
                for v, raw in r: n += spawn[zn, i]; z += (raw <= 0) * spawn[zn, i]; dm += (max(0, v) + 3) * spawn[zn, i]
        return 100 * z / n, dm / n
    print('% of targets where defense cancels the spell / average damage (best limb for single-target, all limbs for area)')
    print('spell group               MP  ' + ''.join(f'   INT {i}   ' for i in (100, 130, 160)))
    for nm, mp, ty, sf in (('single target (Fireball..)', 25, 1, 4), ('area level 1', 36, 0, 0), ('area level 4', 60, 0, 1), ('Drain Heart', 12, 0, 0)):
        for af in ((7,) if nm[0] == 'D' else range(1, 8)): print(f'{nm:18}{AF[af-1]:6} {mp:3}  ' + ''.join('%5.0f%% %5.1f ' % run(i, ty, af, sf, nm[0] in 'sD') for i in (100, 130, 160)))
