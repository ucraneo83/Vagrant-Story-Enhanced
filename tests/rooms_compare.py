"""pc_roompics.py's pictures of both looks beside each other: the Deck picture's 4:3 middle against the original look's, levelled (the light differs by intent). The rooms that fit worst, by shape and by colour.
usage: rooms_compare.py HANDHELD_FOLDER ORIGINAL_FOLDER OUT.png [N]"""
import sys, glob, os
import numpy as np
from PIL import Image, ImageDraw
from multiprocessing import Pool
A, B, OUT = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 24
def load(p, wide):
    im = Image.open(p).convert('RGB'); w, h = im.size
    if wide: c = h * 4 / 3; im = im.crop((int((w - c) / 2), 0, int((w + c) / 2), h))
    return np.asarray(im.resize((96, 72), Image.BOX)).astype(float)
def one(n):
    a, b = load(f'{A}/{n}', True), load(f'{B}/{n}', False); la, lb = a.mean(2), b.mean(2)
    if lb.mean() < 1 and la.mean() < 1: return 0, 0, 0, n
    ga, gb = np.sqrt(la), np.sqrt(lb); shape = 1 - (np.corrcoef(ga.ravel(), gb.ravel())[0, 1] if ga.std() > .1 and gb.std() > .1 else 0)
    ca, cb = a.sum((0, 1)) / max(a.sum(), 1), b.sum((0, 1)) / max(b.sum(), 1)
    return shape, abs(ca - cb).sum(), la.mean() / max(lb.mean(), .5), n
if __name__ == '__main__':
    L = sorted(set(map(os.path.basename, glob.glob(A + '/*.ppm'))) & set(map(os.path.basename, glob.glob(B + '/*.ppm'))))
    with Pool(4) as p: R = p.map(one, L, 16)
    print(len(R), 'pairs; shape off: median %.2f, 95%% %.2f' % (np.median([r[0] for r in R]), np.percentile([r[0] for r in R], 95)), '| colour off: median %.3f, 95%% %.3f' % (np.median([r[1] for r in R]), np.percentile([r[1] for r in R], 95)), '| brightness: median %.2f, lowest %.2f, highest %.2f' % (np.median([r[2] for r in R]), min(r[2] for r in R), max(r[2] for r in R)))
    seen = {}; pick = []
    for key in (lambda r: -r[0], lambda r: -r[1], lambda r: -r[2], lambda r: r[2]):
        k = 0
        for r in sorted(R, key=key):
            room = r[3][:5]
            if seen.get(room, 0) or r[0] == 0: continue
            seen[room] = 1; pick.append(r); k += 1
            if k == N // 4: break
    s = Image.new('RGB', (4 * 480, (len(pick) + 1) // 2 * 300))
    for k, r in enumerate(pick):
        for j, D in enumerate((A, B)):
            im = Image.open(f'{D}/{r[3]}').convert('RGB'); im = im.resize((478, 298) if j == 0 else (397, 298)); ImageDraw.Draw(im).text((3, 3), f'{r[3][:-4]} shape {r[0]:.2f} colour {r[1]:.2f} light {r[2]:.2f}' if j == 0 else 'original look', fill=(255, 255, 0)); s.paste(im, (((k % 2) * 2 + j) * 480, k // 2 * 300))
    s.save(OUT)
