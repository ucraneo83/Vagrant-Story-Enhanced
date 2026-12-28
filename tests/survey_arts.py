"""Break Arts vs normal hits and chains, over all placed enemies. Best limb is picked separately for each move.
usage: survey_arts.py RAM DATA_DIR LBAS_H OUT.csv [FLOOR%]"""
import sys, os, io, struct, contextlib, collections, csv
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); import vsram
FLOOR = int(sys.argv[5]) if len(sys.argv) > 5 else 0; out = sys.argv[4]; sys.argv = sys.argv[:4] + ['/dev/null']
g = {'__name__': 'x', '__file__': here + '/survey.py'}
with contextlib.redirect_stdout(io.StringIO()): exec(open(here + '/survey.py').read(), g)
E, spawn, A, zw, cm, ram = g['E'], g['spawn'], g['A'], g['zw'], g['cm'], g['ram']
CAT = 'dagger sword greatsword axe/mace greataxe staff heavymace polearm crossbow unarmed'.split()
ARTS = []
for i in range(40):
    a = ram[0x4B9DC + 52 * (184 + i):][:52]; hs = []
    for w in struct.unpack_from('<2I', a, 20):
        if w & 127 == 58 and w >> 16 & 63 == 25: hs.append((w >> 27 & 3, w >> 29 & 7, w >> 22 & 31))
    ARTS.append(dict(id=184 + i, name=vsram.name(a[28:]).replace(' 6', ' '), cat=i // 4 + 1, cost=a[3], hits=hs))
def dmg(S, e, L, ty, af, sf):
    a, d, k = cm.physical(S, e, 1, 1, L, ty, af, sf, True); v = a - d; l = e['l'][L]
    if FLOOR and l['types'][k['ty']] < 100 and l['aff'][k['af']] < 100: v = max(v, a * FLOOR // 100)
    return max(0, v) + 3
def best(S, e, hits): return max(sum(dmg(S, e, L, *h) for h in hits) for L in range(6) if e['l'][L]['hp'][1] > 0)
rows = []; T = {}
for S0 in (100, 130, 160):
    for (z, i), e in E.items():
        if not any(l['hp'][1] > 0 for l in e['l']): continue
        for w in zw(z):
            if not 1 <= w['cat'] <= 9: continue
            S = dict(A, str=S0, w=w); n = best(S, e, [(0, 0, 0)]); c = spawn[z, i]
            for t in range(4):
                a = ARTS[(w['cat'] - 1) * 4 + t]; v = best(S, e, a['hits']); r = T.setdefault((S0, a['id']), [0, 0, 0, 0, 0]); r[0] += c; r[1] += c * n * 1.1; r[2] += c * v; r[3] += c * min(v, e['maxhp']); r[4] += c * (v >= 3 * n)
print(f'floor {FLOOR}%.  normal = average normal hit incl. 10% double chance; chain3 = normal + 2 Heavy Shots in a 4-hit chain (about 4 RISK)')
print('art                 weapon     cost hits x |' + ''.join(f'   STR {s}: normal chain3   art  extra/HP |' for s in (100, 130, 160)))
for a in ARTS[:36]:
    s = f"{a['name']:19} {CAT[a['cat'] - 1]:10} {a['cost']:3}   {len(a['hits'])} {1 + a['hits'][0][2] / 10:.1f} |"
    for S0 in (100, 130, 160):
        r = T.get((S0, a['id']))
        if not r: s += '      -  |'; continue
        n, v = r[1] / r[0], r[2] / r[0]; s += f"         {n:6.1f} {n * 2.4 + 3:6.1f} {v:6.1f}   {(v - n) / a['cost']:5.2f} |"; rows.append([a['id'], a['name'], CAT[a['cat'] - 1], a['cost'], S0, round(n, 1), round(v, 1), round((v - n) / a['cost'], 3)])
    print(s)
with open(out, 'w', newline='') as f: o = csv.writer(f); o.writerow('id name weapon cost_hp str normal_avg art_avg extra_damage_per_hp'.split()); o.writerows(rows)
