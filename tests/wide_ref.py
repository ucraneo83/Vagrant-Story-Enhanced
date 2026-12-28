"""The Deck's wide pictures against the PlayStation's of the same scene: for each picture the reference that fits best, in order (its middle 4:3 part, colours levelled, since the light differs by intent), and the pairs that fit worst.
usage (WSL): wide_ref.py PICTURES REFERENCE OUT.png [N] [ID ...]   (PICTURES/ID/f00000.ppm, REFERENCE/ID/n00000.png)"""
import sys, glob, os
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
W, H = 48, 32
def small(im): return np.asarray(im.convert('RGB').resize((W, H), Image.BOX)).astype(np.float32)
def level(a): return (a - a.mean((0, 1))) / (a.std() + 6)
def one(i):
    F = sorted(glob.glob(f'{sys.argv[1]}/{i}/f*.ppm')); R = sorted(glob.glob(f'{sys.argv[2]}/{i}/n*.png'))
    if len(F) < 2 or len(R) < 2: return []
    r = [small(Image.open(x)) for x in R]; rl = np.stack([level(x) for x in r]); out = []; p = []
    for f in F:
        im = Image.open(f); w, h = im.size; k = int(h * 4 / 3); im = im.crop(((w - k) // 2, 0, (w - k) // 2 + k, h)) if k < w else im; a = small(im); p.append((a, level(a)))
    C = np.stack([np.abs(rl - b).mean((1, 2, 3)) for _, b in p]); n, m = C.shape  # the best way through both, never back
    D = np.full((n, m), 1e9, np.float32); B = np.zeros((n, m), int); D[0] = C[0]
    for y in range(1, n): best = np.minimum.accumulate(D[y - 1]); arg = np.maximum.accumulate(np.where(D[y - 1] == best, np.arange(m), 0)); D[y] = C[y] + best; B[y] = arg
    x = int(D[-1].argmin()); path = [x]
    for y in range(n - 1, 0, -1): x = B[y][x]; path.append(x)
    for y, x in enumerate(path[::-1]): out.append((float(C[y, x]), float(p[y][0].mean() - r[x].mean()), F[y], R[x]))
    return out
if __name__ == '__main__':
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 40; ids = sys.argv[5:] or sorted(os.listdir(sys.argv[1]))
    with Pool(3) as pool: res = pool.map(one, ids, 1)
    allp = [x for r in res for x in r]; print(len(allp), 'pictures paired'); 
    for i, r in zip(ids, res):
        if r: print(f'{i:24} {len(r):4} mean {np.mean([x[0] for x in r]):.2f} worst {max(x[0] for x in r):.2f}')
    pick = []; seen = {}
    for x in sorted(allp, key=lambda x: -x[0]):
        k = (os.path.dirname(x[2]), int(x[2][-9:-4]) // 400)
        if k not in seen: seen[k] = 1; pick.append(x)
    pick = pick[:n]; c = 8; S = Image.new('RGB', (1920, 296 * ((len(pick) + c - 1) // c))); d = ImageDraw.Draw(S)
    for k, (a, b, f, r) in enumerate(pick):
        x, y = k % c * 240, k // c * 296; S.paste(Image.open(f).convert('RGB').resize((236, 148)), (x, y)); S.paste(Image.open(r).convert('RGB').resize((196, 140)), (x + 20, y + 150)); d.text((x + 2, y + 1), f'{os.path.basename(os.path.dirname(f))[-13:]} {f[-9:-4]} {a:.2f}', fill=(255, 255, 0)); d.text((x + 22, y + 151), r[-9:-4], fill=(255, 255, 0))
    S.save(sys.argv[3])
