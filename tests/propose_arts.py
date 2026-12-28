"""Compare Break Art balance options over all placed enemies (floor 10%). usage: propose_arts.py RAM DATA_DIR LBAS_H"""
import sys, os, io, contextlib
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); a = sys.argv[1:4]
sys.argv = ['x'] + a + ['/dev/null', '10']; g = {'__name__': 'x', '__file__': here + '/survey_arts.py'}
with contextlib.redirect_stdout(io.StringIO()): exec(open(here + '/survey_arts.py').read(), g)
E, spawn, A, zw, best, ARTS = (g[k] for k in ('E', 'spawn', 'A', 'zw', 'best', 'ARTS'))
# option: (cost by tier, power step by tier for one-strike arts, for two-strike arts); None = stock value. One power step = +10% attack
OPT = {'stock': (None, None, None),
       'A cheaper': ((15, 25, 35, 45), None, None),
       'B stronger': (None, (2, 4, 6, 9), (2, 2, 3, 5)),
       'C both': ((20, 30, 40, 55), (2, 3, 5, 7), (1, 2, 2, 4))}
for S0 in (100, 130, 160):
    print(f'STR {S0}     ' + ''.join(f'| tier {t + 1}: cost  dmg extra/HP ' for t in range(4)) + '| tier order ok')
    N = {}; V = {}
    for nm, (cost, one, two) in OPT.items():
        line = f'{nm:11}'; per = {}
        for a in ARTS[:36]:
            t = (a['id'] - 184) % 4; st = (one if len(a['hits']) == 1 else two); h = list(a['hits'])
            if st: h[0] = (h[0][0], h[0][1], st[t])
            n = v = k = 0
            for (z, i), e in E.items():
                if not any(l['hp'][1] > 0 for l in e['l']): continue
                for w in zw(z):
                    if w['cat'] != a['cat']: continue
                    S = dict(A, str=S0, w=w); c = spawn[z, i]; key = (S0, z, i, w['blade'], w['typev'], w['cls'], w['aff'], w['str'], w['type'])
                    if key not in N: N[key] = best(S, e, [(0, 0, 0)]) * 1.1
                    kk = key + tuple(h)
                    if kk not in V: V[kk] = best(S, e, h)
                    n += c * N[key]; v += c * V[kk]; k += c
            per[a['cat'], t] = (n / k, v / k, cost[t] if cost else a['cost'])
        for t in range(4):
            q = [per[c, t] for c in range(1, 10)]; d = sum(x[1] for x in q) / 9; ex = sum((x[1] - x[0]) / x[2] for x in q) / 9; line += f'|         {q[0][2]:3} {d:5.0f}   {ex:5.2f}   '
        line += f"| {sum(per[c, 0][1] < per[c, 1][1] < per[c, 2][1] < per[c, 3][1] for c in range(1, 10))} of 9 weapons"; print(line)
    m = sum(x[0] for x in (per[c, 0] for c in range(1, 10))) / 9; print(f'   (normal hit {m:.0f}, 4-hit chain with 2 Heavy Shots about {m * 2.4 + 3:.0f})')
