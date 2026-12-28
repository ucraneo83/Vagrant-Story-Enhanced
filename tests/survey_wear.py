"""How long weapons last. usage: survey_wear.py RAM DATA_DIR LBAS_H   (build 0.4 rules: 10% floor)"""
import sys, os, io, contextlib, statistics as st
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); a = sys.argv[1:4]
sys.argv = ['x'] + a + ['/dev/null', '10']; g = {'__name__': 'x', '__file__': here + '/survey_arts.py'}
with contextlib.redirect_stdout(io.StringIO()): exec(open(here + '/survey_arts.py').read(), g)
E, spawn, A, zw, best = (g[k] for k in ('E', 'spawn', 'A', 'zw', 'best'))
W = {}
for z in {z for z, _ in E}:
    for w in zw(z): W.setdefault((w['blade'], w['dp'][1], w['pp'][1]), []).append((z, w))
dp = sorted({k: k[1] for k in W}.values()); pp = sorted(k[2] for k in W)
print(f'{len(W)} weapons on enemies: max DP {dp[0]/100:.0f}-{dp[-1]/100:.0f} shown (median {st.median(dp)/100:.0f}), max PP {pp[0]}-{pp[-1]} (median {st.median(pp):.0f}); starting weapon {A["w"]["dp"][1]/100:.0f} DP, {A["w"]["pp"][1]} PP')
for S0 in (100, 130, 160):
    r = []; hits = []
    for (z, i), e in E.items():
        if not any(l['hp'][1] > 0 for l in e['l']): continue
        for w in zw(z):
            if w['dp'][1] and 1 <= w['cat'] <= 9: d = best(dict(A, str=S0, w=w), e, [(0, 0, 0)]) * 1.1; r += [w['dp'][1] / d] * spawn[z, i]; hits += [(e['maxhp'], d)] * spawn[z, i]
    ph = st.mean(h / d for h, d in hits); q = st.quantiles(r, n=4)
    print(f'STR {S0}: normal hits until fully worn: median {q[1]:.0f} (middle half {q[0]:.0f}-{q[2]:.0f}); hits per enemy about {ph:.0f} -> about {q[1]/ph:.0f} enemies; average damage {st.mean(d for _, d in hits):.0f} = {st.mean(d for _, d in hits)/10:.1f} PP per hit')
def loss(p): # effect of wear on the weapon factor W (100 = neutral)
    return int(p) // 4
print('attack lost at 25/50/75/100% wear, in points of the ~100-130% weapon factor:', [loss(p) for p in (25, 50, 75, 100)])
