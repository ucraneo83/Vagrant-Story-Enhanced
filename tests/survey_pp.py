"""Phantom Points: build-up vs drain over many fights. usage: survey_pp.py RAM DATA_DIR LBAS_H"""
import sys, os, io, contextlib, random, statistics as st
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); a = sys.argv[1:4]
sys.argv = ['x'] + a + ['/dev/null', '10']; g = {'__name__': 'x', '__file__': here + '/survey_arts.py'}
with contextlib.redirect_stdout(io.StringIO()): exec(open(here + '/survey_arts.py').read(), g)
E, spawn, A, zw, best = (g[k] for k in ('E', 'spawn', 'A', 'zw', 'best')); R = random.Random(5)
SEC = 3.1          # measured time per normal attack in the scripted fights
RUN = float(os.environ.get('PP_RUN', '1'))   # part of that time the drain clock runs: it stops during attacks (scene_attackclock.lua)
zones = {z: [e for (q, i), e in E.items() if q == z and any(l['hp'][1] > 0 for l in e['l']) for _ in range(spawn[q, i])] for z in {z for z, _ in E}}
def run(S0, drain, walk, drawn_walking, chain):
    fill = []; dmg = []; kill = []
    for z, es in zones.items():
        if not es: continue
        for w in zw(z):
            if not (1 <= w['cat'] <= 9 and w['pp'][1]): continue
            pp = 0.0; mx = w['pp'][1]; seq = [R.choice(es) for _ in range(12)]
            for e in seq:
                hp = e['maxhp']; t = 0; n = 0
                while hp > 0 and n < 200:
                    d = best(dict(A, str=S0, w=dict(w, pp=(int(pp), mx))), e, [(0, 0, 0)]) if n % 6 == 0 else d
                    links = [1] + ([.7, 0, .7] if chain else []); time = SEC * (1.8 if chain else 1)
                    for q in links: hp -= d * q; pp += int(d * q) // 10
                    pp = max(0, min(mx, pp) - time * RUN / drain); t += time; n += 1; dmg.append(d)
                fill.append(pp / mx); kill.append(t)
                if drawn_walking: pp = max(0, pp - walk / drain)
    return 100 * st.mean(fill), st.mean(dmg), st.mean(kill)
print('average PP fill after each fight / average normal hit / seconds per enemy; drain in the game: 1 PP per 3 s while the weapon is drawn, none when put away')
for S0 in (100, 130, 160):
    for nm, args in (('put away between fights', (30, False, False)), ('drawn, 30 s between fights', (30, True, False)), ('same, 4-hit chains', (30, True, True))):
        s, h = run(S0, 3, *args), run(S0, 6, *args); print(f'STR {S0} {nm:27} stock {s[0]:4.0f}% {s[1]:5.1f} {s[2]:5.0f}s | half drain {h[0]:4.0f}% {h[1]:5.1f} {h[2]:5.0f}s')
