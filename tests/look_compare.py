"""The remastered look against the original look, scene by scene: pictures that are much darker or brighter than the original's middle part at the same frame (a dark room, a missing fade).
usage: look_compare.py REMASTERED_FOLDER ORIGINAL_FOLDER"""
import sys, glob, os
from multiprocessing import Pool
import numpy as np
from PIL import Image
def small(f): a = Image.open(f).convert('RGB'); return np.asarray(a.resize((64, 40) if a.width / a.height > 1.4 else (54, 40))).astype(float).mean(2)
def one(t):
    f, L = t; n = int(os.path.basename(f)[1:6]); c = small(f)[:, 5:59]; N = [x for x in L if abs(int(os.path.basename(x)[1:6]) - n) <= 60]
    if not N: return None
    m = [(abs(c.mean() - small(x).mean()), c.mean(), small(x).mean()) for x in N]; d, a, b = min(m); return d, a, b, f
if __name__ == '__main__':
    W = [(f, sorted(glob.glob(f'{sys.argv[2]}/{os.path.basename(d)}/*.ppm'))) for d in sorted(glob.glob(sys.argv[1] + '/room*')) for f in sorted(glob.glob(d + '/*.ppm'))]
    with Pool(6) as p: R = sorted([r for r in p.map(one, W, 8) if r], reverse=True)
    print(len(R), 'pictures compared'); [print(f'off by {d:5.1f}: {a:5.1f} against {b:5.1f}  {f[-27:]}') for d, a, b, f in R[:16]]
