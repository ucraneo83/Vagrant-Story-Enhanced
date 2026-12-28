"""Attack vs defense for every enemy placed on the disc. usage: survey.py RAM DATA_DIR LBAS_H OUT.csv
Raw records become battle stats through the game's own apply* functions (run in mips.py)."""
import sys, os, struct, glob, re, csv, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mips, vsram, check_model as cm
ram = open(sys.argv[1], 'rb').read(); D = sys.argv[2]; c = mips.Cpu(ram); m = cm.Blob(c.m)
ash = next(a for a in vsram.actors(m) if a['slot'] == 0)['st']
SCR, OUT = 0x801F0000, 0x801F2000
def convert(rec):
    c.put(SCR, rec); c.put(OUT, bytes(2404))
    c.put(OUT, rec[4:28]); hp, mp = struct.unpack_from('<hh', rec, 28); st, it, ag = rec[32:35]
    c.put(OUT + 24, struct.pack('<hhhhHHHHHHH', hp, hp, mp, mp, 0, st, st, it, it, ag, ag))
    # third byte group: reach:5, class:3 in the record; class sits in the low bits of +0x37 in the stats
    c.put(OUT + 0x37, bytes([rec[3] >> 5]))
    c.call(0x8006A334, OUT + 60, SCR + 52); c.call(0x8006A65C, OUT + 468, SCR + 320); c.call(0x8006A8EC, OUT + 824, SCR + 516)
    for i in range(6):
        l = SCR + 568 + 92 * i; o = OUT + 920 + 220 * i; r = rec[568 + 92 * i:568 + 92 * (i + 1)]
        h, = struct.unpack_from('<H', r); t = struct.unpack_from('<12b', r, 4)
        c.put(o, struct.pack('<hh', h, h)); c.put(o + 8, struct.pack('<4h', *t[:4])); c.put(o + 16, struct.pack('<7h', *t[4:11]))
        c.call(0x8006A9F0, o + 0x20, l + 32)
    return vsram.stats(m, OUT)
lba = {int(v): n for n, v in re.findall(r'VS_(MAP\d+)_MPD_LBA (\d+)', open(sys.argv[3]).read())}
spawn = collections.Counter(); E = {}; rooms = {}
for f in sorted(glob.glob(D + '/MAP/ZONE*.ZND')):
    z = int(re.search(r'ZONE(\d+)', f)[1]); b = open(f, 'rb').read()
    if len(b) < 32: continue
    mo, ml, eo, el = struct.unpack_from('<4I', b)
    if not el: continue
    n, = struct.unpack_from('<I', b, eo); recs = [b[eo + 4 + 8 * n + 0x464 * i:][:0x464] for i in range(n)]
    for j in range(ml // 8):
        l, s = struct.unpack_from('<II', b, mo + 8 * j); nm = lba.get(l)
        if not nm: continue
        d = open(f'{D}/MAP/{nm}.MPD', 'rb').read(); po, pl = struct.unpack_from('<II', d, 32)
        for k in range(pl // 0x28):
            idx = d[po + 0x28 * k + 1]
            if idx < n: spawn[z, idx] += 1; rooms.setdefault(z, {}).setdefault(j, []).append(idx)
    for i in range(n):
        if spawn[z, i]: E[z, i] = convert(recs[i])
print('zones with placed enemies', len({z for z, _ in E}), '| distinct enemy records', len(E), '| placements', sum(spawn.values()))
print('zone 9 map 0 spawns (RAM said 0,1,2):', rooms[9].get(0))
bat = E[9, 5]; print('bat from disc: str', bat['str'], 'limb0', bat['l'][0]['types'], bat['l'][0]['aff'][:7])
A = ash; start = A['w']; print('bat class', bat['cls'])
def drawn(e): return 1   # engaged enemies always have it set
def test(weapons, S0):
    """over placements x weapons: share of limb hits with attack<=defense, and share where even the best limb gives 0"""
    lt = l0 = et = e0 = 0; vals = []
    for (z, i), e in E.items():
        for w in weapons(z):
            S = dict(A, str=S0, w=w); best = -10**9
            for L in range(6):
                if e['l'][L]['hp'][1] <= 0: continue
                a, d = cm.physical(S, e, 1, drawn(e), L, 0, 0, 0); lt += spawn[z, i]; l0 += (a <= d) * spawn[z, i]; best = max(best, a - d); vals.append((a - d, a, d))
            if best > -10**9: et += spawn[z, i]; e0 += (best <= 0) * spawn[z, i]
    return l0, lt, e0, et, vals
def zw(z):   # weapons carried by enemies placed in the same zone, as found gear with full DP and no PP
    r = {}
    for (q, i), e in E.items():
        w = e['w']
        if q == z and w['blade']: r[w['blade'], w['type'], w['typev'], w['str'], w['cls'], w['aff']] = dict(w, dp=(w['dp'][1],) * 2, pp=(0, w['pp'][1]))
    return list(r.values())
print('\nloadout                        STR | limb hits where defense cancels attack | enemies where even the best limb gives 0')
for nm, ws in (('starting weapon, all zones', lambda z: [start]), ('starting weapon, zone 9 only', lambda z: [start] if z == 9 else []), ('weapons found in same zone', zw)):
    for S0 in (100, 115, 130):
        a, b, x, y, v = test(ws, S0); print(f'{nm:30} {S0:3} | {a:6} of {b:6} = {100 * a / b:5.1f}% | {x:5} of {y:5} = {100 * x / y:5.1f}%')
with open(sys.argv[4], 'w', newline='') as f:
    o = csv.writer(f); o.writerow('zone record name placements hp str class limb limb_hp blunt edged piercing phys air fire earth water light dark armor_str attack_start_weapon defense'.split())
    for (z, i), e in sorted(E.items()):
        for L, l in enumerate(e['l']):
            if l['hp'][1] > 0: o.writerow([z, i, e['name'], spawn[z, i], e['maxhp'], e['str'], e['cls'], L, l['hp'][1], *l['types'][1:], *l['aff'][:7], l['str'], *cm.physical(A, e, 1, drawn(e), L, 0, 0, 0)])
# how the outcome is spread, and which part of defense does it
_, _, _, _, v = test(zw, 100)
b = collections.Counter('<=0 (only 1-5 random)' if x <= 0 else '1-9' if x < 10 else '10-29' if x < 30 else '30+' for x, _, _ in v); t = sum(b.values())
print('\nsame-zone weapons, STR 100, spread of attack-defense:', {k: f'{100 * n / t:.1f}%' for k, n in b.most_common()})
def why(neutral_limb, neutral_weapon):
    n0 = n = 0
    for (z, i), e in E.items():
        for w in zw(z):
            w2 = dict(w, cls=tuple(max(0, q) for q in w['cls']), aff=tuple(max(0, q) for q in w['aff'])) if neutral_weapon else w
            for L in range(6):
                l = e['l'][L]
                if l['hp'][1] <= 0: continue
                e2 = dict(e, l=[dict(k, types=tuple(min(0, q) for q in k['types']), aff=tuple(min(0, q) for q in k['aff'])) for k in e['l']]) if neutral_limb else e
                a, d = cm.physical(dict(A, w=w2), e2, 1, 1, L, 0, 0, 0); n += spawn[z, i]; n0 += (a <= d) * spawn[z, i]
    return 100 * n0 / n
print(f'cancelled as is {why(0,0):.1f}% | without weapon-side negatives {why(0,1):.1f}% | without limb resistances {why(1,0):.1f}%')
print('worst zones (start STR, same-zone weapons):')
rows = []
for z in sorted({z for z, _ in E}):
    r = test(lambda q: zw(q) if q == z else [], 100)
    if r[1]: rows.append((100 * r[0] / r[1], z, r[1], 100 * r[2] / max(1, r[3])))
for p, z, n, x in sorted(rows, reverse=True)[:8]: print(f'  zone {z:3} cancelled {p:5.1f}% of {n} | best limb still 0: {x:.1f}%  e.g.', sorted({e["name"] for (q, _), e in E.items() if q == z})[:4])
print('\nsensitivity, same-zone weapons: % of limb hits cancelled')
def sens(S0, pp=0, res=1.0, typ=True, aff=True):
    n = n0 = 0
    for (z, i), e in E.items():
        soft = lambda t, on: tuple(int(q * res) if q > 0 and on else q for q in t)
        e2 = dict(e, l=[dict(k, types=soft(k['types'], typ), aff=soft(k['aff'], aff)) for k in e['l']])
        for w in zw(z):
            w2 = dict(w, pp=(w['pp'][1], w['pp'][1])) if pp else w
            for L in range(6):
                if e['l'][L]['hp'][1] <= 0: continue
                a, d = cm.physical(dict(A, str=S0, w=w2), e2, 1, 1, L, 0, 0, 0); n += spawn[z, i]; n0 += (a <= d) * spawn[z, i]
    return 100 * n0 / n
print('STR            ' + ''.join(f'{s:8}' for s in (100, 130, 160, 200)))
for nm, k in (('stock', {}), ('full Phantom Pts', dict(pp=1)), ('resist x0.7', dict(res=.7)), ('resist x0.5', dict(res=.5)), ('no type resist', dict(res=0, aff=False)), ('no affin resist', dict(res=0, typ=False))):
    print(f'{nm:16}' + ''.join(f'{sens(s, **k):7.1f}%' for s in (100, 130, 160, 200)))
