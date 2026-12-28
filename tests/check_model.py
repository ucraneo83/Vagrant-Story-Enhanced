"""Compare the documented physical-damage formula with what the running game computed. usage: check_model.py hits.bin..."""
import struct, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vsram
def q(a, b): r = abs(a) // abs(b); return r if (a < 0) == (b < 0) else -r      # C division
def s16(v): return ((v + 0x8000) & 0xFFFF) - 0x8000
PPB = [100] * 9 + [50, 100, 0]
def physical(S, T, sd, td, limb, htype, haff, statf, parts=False):
    """attack, defense exactly as getPhysicalAttackDamage builds them (before gems, floor and random)"""
    w, a, L, A2, sh = S['w'], S['a'], T['l'][limb], T['a'], T['s']
    ty = htype or w['type'] or 1
    if haff: af = haff - 1
    elif not sd & 1 or w['blade'] == 0: af = 0
    else:
        m = af = 0
        for i in range(7):
            if m < w['aff'][i]: m, af = w['aff'][i], i
    val, wd = S['str'], 0
    if sd & 1:
        val += w['str']; wd = s16(w['cls'][T['cls']] + w['typev'] + w['aff'][af])
        if w['dp'][1]: wd -= q((w['dp'][1] - w['dp'][0]) * 100, w['dp'][1])
        if w['pp'][1]: wd += q(w['pp'][0] * PPB[w['cat']], w['pp'][1])
    val += a['str']; wd += a['types'][ty] + a['cls'][T['cls']] + a['aff'][af]; wd = q(wd, 4) + 100
    body = L['types'][ty] + L['aff'][af] + 100
    arm = L['acls'][S['cls']] + L['atypes'][ty] + L['aaff'][af] + 100
    if L['dp'][1]: arm -= q(q((L['dp'][1] - L['dp'][0]) * 100, L['dp'][1]), 4)
    ss, sf = 0, 100
    if td & 1:
        ss = sh['str']; sf += sh['types'][ty] + sh['aff'][af] + sh['cls'][S['cls']]
        if sh['dp'][1]: sf -= q(q((sh['dp'][1] - sh['dp'][0]) * 100, sh['dp'][1]), 4)
        if sh['pp'][1]: sf += q(q(sh['pp'][0] * 100, sh['pp'][1]), 4)
    body += A2['types'][ty] + A2['cls'][S['cls']] + A2['aff'][af]
    atk = q(q(val * wd, 100) * (statf * 10 + 100), 100)
    dfn = q((T['str'] + A2['str'] - 20) * body + ss * sf + L['str'] * arm, T['risk'] // 2 + 100)
    return (atk, dfn, dict(ty=ty, af=af, wd=wd, body=body, arm=arm)) if parts else (atk, dfn)
class Blob(vsram.Ram):
    def __init__(s, b): s.b = b
def hits(path):
    d = open(path, 'rb').read(); n = 4 + 36 + 52 + 2 * 2404 + 8
    for o in range(0, len(d) - n + 1, n):
        assert d[o:o + 4] == b'HIT1'
        fr, rnd, app, nh, raw, res, sa, ta, limb = struct.unpack_from('<9i', d, o + 4); A = d[o + 40:o + 92]
        S = vsram.stats(Blob(d[o + 92:o + 2496]), 0); T = vsram.stats(Blob(d[o + 2496:o + 4900]), 0); sd, td = struct.unpack_from('<2I', d, o + 4900)
        h, = struct.unpack_from('<I', A, 20 + 4 * nh)
        yield dict(frame=fr, rnd=rnd, raw=raw, res=res, sa=sa, ta=ta, limb=limb, action=A[0], S=S, T=T, sd=sd, td=td, type=h >> 27 & 3, aff=h >> 29 & 7, statf=h >> 22 & 31)
if __name__ == '__main__':
    good = tot = 0; rows = {}
    for p in sys.argv[1:]:
        for x in hits(p):
            a, d, k = physical(x['S'], x['T'], x['sd'], x['td'], x['limb'], x['type'], x['aff'], x['statf'], True); tot += 1; ok = a - d == x['raw']; good += ok
            base = max(0, x['raw'])
            if x['rnd']: ok2 = x['res'] in [v for r in range(1, 6) for v in (base + r, 2 * (base + r))]
            else: ok2 = x['res'] == base
            if not (ok and ok2): print('MISMATCH', x['frame'], x['sa'], x['ta'], 'limb', x['limb'], 'model', a, d, a - d, 'game', x['raw'], x['res'], k)
            if x['rnd']: rows.setdefault((x['S']['name'], x['T']['name'], x['limb'], x['action'], a, d), []).append(x['res'])
    print(f'attack-defense: model equals game in {good} of {tot} calls')
    for (s, t, l, ac, a, d), v in sorted(rows.items()): print(f'{s[:12]:12} -> {t[:12]:12} limb {l} action {ac} attack {a:4} defense {d:4} | {len(v):3} hits, damage {min(v)}-{max(v)}: {sorted(v)}')
