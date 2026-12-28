"""When would a weak-hit hint appear and what would it say? usage: survey_hint.py RAM DATA_DIR LBAS_H"""
import sys, os, io, contextlib, collections
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); a = sys.argv[1:4]; sys.argv = ['x'] + a + ['/dev/null']
g = {'__name__': 'x', '__file__': here + '/survey.py'}
with contextlib.redirect_stdout(io.StringIO()): exec(open(here + '/survey.py').read(), g)
E, spawn, A, zw, cm = (g[k] for k in ('E', 'spawn', 'A', 'zw', 'cm'))
low = lambda t, i: tuple(min(0, v) if k == i else v for k, v in enumerate(t)); up = lambda t, i: tuple(max(0, v) if k == i else v for k, v in enumerate(t))
def reasons(S, e, L):
    """raw result, attack, and how much each single cause costs"""
    at, d, k = cm.physical(S, e, 1, 1, L, 0, 0, 0, True); raw = at - d; ty, af = k['ty'], k['af']
    def without(S2, limb): e2 = dict(e, l=[limb if i == L else x for i, x in enumerate(e['l'])]); p, q = cm.physical(S2, e2, 1, 1, L, ty, af + 1, 0); return p - q - raw
    l = e['l'][L]; w = S['w']
    return raw, at, dict(affinity=without(S, dict(l, aff=low(l['aff'], af), aaff=low(l['aaff'], af))), type=without(S, dict(l, types=low(l['types'], ty), atypes=low(l['atypes'], ty))),
                         cls=without(dict(S, w=dict(w, cls=up(w['cls'], e['cls']))), l), worn=without(dict(S, w=dict(w, dp=(w['dp'][1],) * 2)), l)), l['aff'][af] >= 100 or l['types'][ty] >= 100
if __name__ == '__main__':
    for S0 in (100, 130, 160):
        for pct in (15, 20, 25):
            c = collections.Counter(); n = 0
            for (z, i), e in E.items():
                for w in zw(z):
                    for L in range(6):
                        if e['l'][L]['hp'][1] <= 0: continue
                        raw, at, r, imm = reasons(dict(A, str=S0, w=w), e, L); n += spawn[z, i]
                        if raw * 100 >= at * pct: continue
                        k = max(r, key=r.get); c['immune' if imm else k if r[k] * 100 >= at * 8 else 'tough'] += spawn[z, i]
            t = sum(c.values()); print(f'STR {S0} hint below {pct}% of attack: shown on {100 * t / n:4.1f}% of targets |', ', '.join(f'{k} {100 * v / t:.0f}%' for k, v in c.most_common()))
    s = collections.Counter()
    for (z, i), e in E.items():
        if z == 9:
            for L in range(6):
                if e['l'][L]['hp'][1] > 0: raw, at, r, _ = reasons(A, e, L); s['hint' if raw * 5 < at else 'none'] += spawn[z, i]
    print('starting area, starting sword:', dict(s))
