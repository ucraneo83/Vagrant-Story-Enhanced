"""Looks for a strip along the edges of the pictures: a straight line, close to an edge, over a good part of the height or width, where the picture changes at once.
usage (WSL): edge_scan.py DIR ...   (folders with f*.ppm; the 4:3 look has black bars, which are cut off first)"""
import sys, pathlib, concurrent.futures as F, numpy as np
from PIL import Image
def scan(f):
    a = np.asarray(Image.open(f).convert('RGB')).astype(int); lit = a.max((0, 2)) > 6
    if not lit.any(): return []
    x0, x1 = lit.argmax(), len(lit) - lit[::-1].argmax(); a = a[:, x0:x1]; out = []
    if a.shape[1] < 200: return []
    for name, b in (('left', a), ('right', a[:, ::-1]), ('top', a.transpose(1, 0, 2)), ('bottom', a[::-1].transpose(1, 0, 2))):
        c = b[:, :90].astype(int); s = np.abs(np.diff(c, axis=1)).max(2); near = np.maximum(np.roll(s, 2, 1), np.roll(s, -2, 1)); hit = ((s > 14) & (s > 3 * near + 6)).mean(0); hit[:1] = hit[-3:] = 0; k = int(hit.argmax())
        if hit[k] > .18: out.append((name, k + 1, round(float(hit[k]), 2)))
    return out
if __name__ == '__main__':
    L = [f for d in sys.argv[1:] for f in sorted(pathlib.Path(d).glob('f*.ppm')) if '.capture' not in f.name]
    with F.ProcessPoolExecutor(4) as x:
        for f, r in zip(L, x.map(scan, L, chunksize=8)):
            if r: print(f.parent.name[:16], f.stem, *r)
    print(len(L), 'pictures')
