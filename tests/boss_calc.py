"""Hits to defeat each boss, original vs enhanced. usage: boss_calc.py RAM DATA_DIR LBAS_H STR"""
import sys, os, io, contextlib, re, math, statistics as st
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); a = sys.argv[1:4]; S0 = int(sys.argv[4]); sys.argv = ['x'] + a + ['/dev/null', '0']
g = {'__name__': 'x', '__file__': here + '/survey_arts.py'}
with contextlib.redirect_stdout(io.StringIO()): exec(open(here + '/survey_arts.py').read(), g)
E, A, zw, cm, ARTS = (g[k] for k in ('E', 'A', 'zw', 'cm', 'ARTS'))
cfg = re.sub(r'/\*.*?\*/', '', open(here + '/../psx/enh/config.h').read(), flags=re.S).replace('\\\n', ''); num = lambda n: [int(x) for x in re.search(rf'#define {n} (.*)', cfg)[1].split(',') if x.strip()]
POW, COST = num('ENH_ART_POWER'), num('ENH_ART_COSTS')
def one(S, e, L, ty, af, sf, enh, psf=None):
    x, d, k = cm.physical(S, e, 1, 1, L, ty, af, sf, True); v = x - d
    if enh:
        if psf is not None: y = x * (10 + psf) // (10 + sf); v += y - x; x = y
        l = e['l'][L]
        if l['types'][k['ty']] < 100 and l['aff'][k['af']] < 100: v = max(v, x * 10 // 100)
    return max(0, v) + 3
def best(S, e, hits, enh, art=None): return max(sum(one(S, e, L, *h, enh, POW[art] if art is not None and i == 0 else None) for i, h in enumerate(hits)) for L in range(6) if e['l'][L]['hp'][1] > 0)
ALL = {}
for z in {z for z, _ in E}:
    for w in zw(z):
        if 1 <= w['cat'] <= 9: ALL[w['blade'], w['typev'], w['str'], w['cls'], w['aff']] = w
ALL = list(ALL.values()); B = [('Dullahan', 11, 0), ('Minotaur', 12, 0), ('Lizardman', 14, 0), ('Golem', 16, 0), ('Dragon', 17, 0), ('Iron Crab', 22, 0), ('Duane', 32, 0), ('Grissom', 40, 1), ('Dark Crusader', 40, 2), ('Rosencrantz', 29, 0), ('Kali', 31, 0), ('Giant Crab', 48, 0), ('Neesa', 49, 4), ('Tieger', 49, 5), ('Nightmare', 25, 0), ('Arch Dragon', 24, 1), ('Damascus Crab', 41, 0), ('Guildenstern', 27, 1), ('Asura', 56, 0)]
print(f'STR {S0}: attacks to win, original -> 0.9.  "poor" / "good" = weapon at the 25th / 90th percentile of the {len(ALL)} in the game, best body part')
print(f"{'boss':14} {'HP':>4} | normal poor     good   | 6-hit chains poor   good  | tier 4 Break Arts poor (HP cost)       good (HP cost)")
for n, z, i in B:
    if (z, i) not in E: print(n, 'not placed'); continue
    e = E[z, i]; H = e['maxhp']; r = f'{n:14} {H:4} |'
    rank = sorted(ALL, key=lambda w: best(dict(A, str=S0, w=w), e, [(0, 0, 0)], 0)); W = [rank[len(rank) // 4], rank[len(rank) * 9 // 10]]
    c = lambda d: math.ceil(H / d)
    N = [[best(dict(A, str=S0, w=w), e, [(0, 0, 0)], q) for q in (0, 1)] for w in W]
    r += ''.join(f'  {c(o):3} -> {c(k):3} ' for o, k in N) + '|' + ''.join(f'  {c(o * 3.1 + 9):3} -> {c(k * 3.1 + 9):3} ' for o, k in N) + '|'      # chain: first hit + 3 Heavy Shots at 70% + small extras
    for w in W:
        t = (w['cat'] - 1) * 4 + 3; x = ARTS[t]; o, k = (best(dict(A, str=S0, w=w), e, x['hits'], q, t if q else None) for q in (0, 1)); r += f'  {c(o):3} ({c(o) * 75:4}) -> {c(k):3} ({c(k) * COST[3]:4})'
    print(r)
