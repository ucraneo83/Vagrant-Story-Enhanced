"""Pictures that do not fit their neighbours: for up to 8 pictures the screen shows something that the pictures before and after, alike each other, do not (a flash of black, an old speech bubble, credits gone for a moment).
usage (WSL): pc_oddpics.py of_TAG [LEAST]     exit code 1 when there are any.  LEAST: the smallest mean difference that counts (0.25; thin text on black is about 0.5)"""
import sys, pathlib, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor as TP
O = pathlib.Path(__file__).resolve().parents[1] / 'game/PC-tests' / sys.argv[1]; least = float(sys.argv[2]) if len(sys.argv) > 2 else .25; G = {}; bad = 0
for f in O.glob('*.[0-9][0-9][0-9][0-9].ppm'): a, b, _ = f.name.split('.'); G.setdefault(int(a), []).append((int(b), f))
rd = lambda x: np.asarray(Image.open(x[1]).convert('RGB').reduce(2)).astype(np.int16); d = lambda p, q: np.abs(p - q).mean()
for a in sorted(G):
    L = sorted(G[a])
    with TP(4) as t: I = list(t.map(rd, L))
    s = next((i for i, x in enumerate(I) if x.mean() > .2), len(I))   # (a program started from a snapshot shows black for some pictures)
    i, n = s + 1, 0
    while i < len(I) - 1:
        for w in range(1, 9):
            if i + w >= len(I): break
            e, f, k = d(I[i], I[i - 1]), d(I[i + w - 1], I[i + w]), d(I[i - 1], I[i + w])
            if min(e, f) > least and k < min(e, f) * .5: print('  odd: picture', L[i][0] - L[0][0], 'for', w, f'in {e:.2f} out {f:.2f} before/after {k:.2f}'); n += 1; i += w; break
        i += 1
    bad += n; print(a, len(L), 'pictures from', s, 'ODD' if n else 'nothing odd', n or '')
print('CHECK' if bad else 'all as expected'); sys.exit(bad > 0)
