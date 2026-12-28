"""Effect of the floor over all placed enemies. usage: survey_floor.py RAM DATA_DIR LBAS_H PERCENT"""
import sys, os, io, contextlib
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); pct = int(sys.argv.pop()); sys.argv.append('/dev/null')
g = {'__name__': 'x', '__file__': here + '/survey.py'}
with contextlib.redirect_stdout(io.StringIO()): exec(open(here + '/survey.py').read(), g)
E, spawn, A, zw, cm = g['E'], g['spawn'], g['A'], g['zw'], g['cm']
print('zone set / STR | hits raised | average hit before -> after (incl. +3 average random) | intended immunity kept')
for nm, zs in (('zone 9', {9}), ('all zones', None)):
    for S0 in (100, 130, 160):
        n = up = im = b = a2 = 0
        for (z, i), e in E.items():
            if zs and z not in zs: continue
            for w in ([A['w']] if zs else zw(z)):
                for L in range(6):
                    l = e['l'][L]
                    if l['hp'][1] <= 0: continue
                    a, d, k = cm.physical(dict(A, str=S0, w=w), e, 1, 1, L, 0, 0, 0, True); c = spawn[z, i]; v = a - d; least = a * pct // 100
                    imm = l['types'][k['ty']] >= 100 or l['aff'][k['af']] >= 100; r = not imm and v < least
                    n += c; up += c * r; im += c * (imm and v < least); b += c * (max(0, v) + 3); a2 += c * (max(0, least if r else v) + 3)
        print(f'{nm:9} {S0} | {100 * up / n:5.1f}% | {b / n:5.1f} -> {a2 / n:5.1f} | {100 * im / n:.2f}%')
