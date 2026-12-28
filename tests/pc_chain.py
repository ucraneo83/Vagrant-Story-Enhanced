"""Chain presses on the PC version at several moments after the hit, each in a fresh game (no graphics), our change off and on.
Normal mode, first link: the original accepts 1-8 ticks, ours 1-10. usage: pc_chain.py CARD [MOMENT ...]"""
import os, subprocess, sys, pathlib, re, concurrent.futures as F
H = pathlib.Path(__file__).parent; moments = [int(x) for x in sys.argv[2:]] or [0, 2, 6, 8, 10, 12]; LIMIT = {0: 8, 1: 10}
def one(j):
    n, v, t = j
    try: o = subprocess.run([sys.executable, '-u', str(H / 'pc_rules.py'), 'chain', sys.argv[1], str(47610 + n), str(v), str(t)], capture_output=True, text=True, errors='replace', timeout=int(os.environ.get('LIMIT', 75))).stdout
    except subprocess.TimeoutExpired as x: o = (x.stdout or b'').decode(errors='replace') + ' TIMEOUT'
    m = re.search(r'accepted \{-?\d+: \((-?\d+), (\d)\)\}', o); return v, t, (int(m[1]), int(m[2])) if m else o[-200:].replace('\n', ' ')
jobs = [(i, v, t) for i, (t, v) in enumerate((t, v) for t in moments for v in (0, 1))]; bad = 0
with F.ThreadPoolExecutor(4) as pool:
    for v, t, r in pool.map(one, jobs):
        good = isinstance(r, tuple) and r[1] == (0 < r[0] <= LIMIT[v]); bad += not good; print(('original', 'enhanced')[v], 'aimed at', t, '-> pressed at, accepted', r, 'ok' if good else 'CHECK', flush=True)
print('all as expected' if not bad else f'{bad} to check')
