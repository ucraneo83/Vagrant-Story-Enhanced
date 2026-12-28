"""Lines the PC version's pictures of a story scene up with the PlayStation's (scene_ref.py) and shows where they differ most.
usage (WSL): scene_diff.py REF_DIR PC_DIR OUT_DIR ID ...   PC_DIR/ID/f*.ppm = pc_scenes.py with the original look (4:3 part of the window is compared)
prints per scene: worst difference, and writes OUT_DIR/ID.png: PlayStation above, PC below, the pairs that differ most (one per shot)"""
import sys, pathlib, concurrent.futures as F, numpy as np
from PIL import Image, ImageDraw, ImageFilter
R, C, O = map(pathlib.Path, sys.argv[1:4]); O.mkdir(parents=True, exist_ok=True); W, H = 64, 48
def small(im): return np.asarray(im.filter(ImageFilter.BoxBlur(3)).resize((W, H), Image.BOX), float)
def pc(f):
    im = Image.open(f); w = round(im.height * 4 / 3); x = (im.width - w) // 2; return im.resize((320, 240), Image.BOX, (x, 0, x + w, im.height), 2.0).convert('RGB')
def ref(f): im = Image.open(f).convert('RGB'); return im.resize((320, 240), Image.BOX)
def one(i):
    a = [(int(f.stem[1:]), ref(f)) for f in sorted((R / i).glob('n*.png'))]; b = [(int(f.stem[1:]), pc(f)) for f in sorted((C / i).glob('f*.ppm')) if '.capture' not in f.name]
    if not a or not b: return i, 'no pictures', len(a), len(b)
    A = np.stack([small(x) for _, x in a]); B = np.stack([small(x) for _, x in b]); n, m = len(A), len(B)
    D = np.stack([np.minimum(np.abs(A - y), 60).mean((1, 2, 3)) for y in B], 1)                       # n x m, the talk boxes' text may be a letter apart
    S = np.full((n + 1, m + 1), 1e9); S[:, 0] = 0; T = np.zeros((n + 1, m + 1), 'i1')                  # a path that only goes forward: every PC picture gets one of the PlayStation
    for q in range(1, m + 1):
        best = np.minimum.accumulate(S[:, q - 1]); S[1:, q] = D[:, q - 1] + best[1:]
    path = []; p = int(np.argmin(S[1:, m])) + 1
    for q in range(m, 0, -1): path.append((p - 1, q - 1)); p = int(np.argmin(S[1:p + 1, q - 1])) + 1 if q > 1 else p
    path = path[::-1]; d = np.array([D[p, q] for p, q in path]); pick = []
    for k in np.argsort(-d):
        if all(abs(k - z) > 6 for z in pick): pick.append(int(k))
        if len(pick) == 12: break
    s = Image.new('RGB', (6 * 324, 2 * 500), (40, 40, 40)); t = ImageDraw.Draw(s)
    for c, k in enumerate(sorted(pick)):
        p, q = path[k]; x, y = c % 6 * 324, c // 6 * 500; s.paste(a[p][1], (x, y + 12)); s.paste(b[q][1], (x, y + 254)); t.text((x + 2, y), f'PS {a[p][0]}  PC {b[q][0]}  diff {d[k]:.1f}', fill=(255, 255, 0))
    s.save(O / f'{i}.png'); return i, f'worst {d.max():.1f} mean {d.mean():.1f}', 'over 8:', [b[q][0] for (p, q), v in zip(path, d) if v > 8][:40]
if __name__ == '__main__':
    with F.ProcessPoolExecutor(2) as x:
        for r in x.map(one, sys.argv[4:]): print(*r, flush=True)
