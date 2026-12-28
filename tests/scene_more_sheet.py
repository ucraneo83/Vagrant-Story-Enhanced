"""The PlayStation's pictures of a scene and ours, one above the other, lined up by the order of the shots. usage (WSL): scene_more_sheet.py REF PCDIR OUT.png ID [COLUMNS]
Both are cut into shots (a jump between two pictures); each picture of the PlayStation gets ours with the most alike small picture near the same share of the scene."""
import sys, pathlib, numpy as np
from PIL import Image, ImageDraw
ref, pc, out, k = pathlib.Path(sys.argv[1]).expanduser() / sys.argv[4], pathlib.Path(sys.argv[2]) / sys.argv[4], sys.argv[3], sys.argv[4]; cols = int(sys.argv[5]) if len(sys.argv) > 5 else 10
A = [(int(f.stem[1:]), Image.open(f).convert('RGB')) for f in sorted(ref.glob('n*.png'))]; B = [(int(f.stem), Image.open(f).convert('RGB')) for f in sorted(pc.glob('*.ppm'))]
def small(i, wide):
    w, h = i.size
    if wide: x = int((w - h * 4 / 3) / 2); i = i.crop((x, 0, w - x, h))
    v = np.asarray(i.resize((16, 12), Image.BILINEAR)).astype(float); return v
def dark(i): return np.asarray(i.resize((32, 24))).mean() < 2
while A and dark(A[0][1]): A.pop(0)
while B and dark(B[0][1]): B.pop(0)
if not A or not B: print(k, 'nothing to compare: PlayStation', len(A), 'ours', len(B)); sys.exit(3)
a = [small(i, False) for _, i in A]; b = [small(i, True) for _, i in B]; n, m = len(a), len(b); C = np.full((n + 1, m + 1), 1e9); C[0, :] = 0; M = np.zeros((n, m))
for i in range(n):
    for j in range(m): M[i, j] = np.abs(a[i] - b[j]).mean()
D = np.full((n, m), 1e9); W = np.zeros((n, m), int)   # the cheapest way through both, forward only
for j in range(m): D[0, j] = M[0, j] + .3 * j
for i in range(1, n):
    best, at = 1e9, 0
    for j in range(m):
        if D[i - 1, j] < best: best, at = D[i - 1, j], j
        D[i, j] = M[i, j] + best; W[i, j] = at
j = int(D[-1].argmin()); P = [0] * n
for i in range(n - 1, -1, -1): P[i] = j; j = W[i, j] if i else j
s = [M[i, P[i]] for i in range(n)]; order = range(n) if n <= cols * 5 else sorted(sorted(range(n), key=lambda i: -s[i])[:cols * 2] + list(range(0, n, max(1, n // (cols * 3)))))
order = sorted(set(order)); w, h1, h2 = 224, 168, 140; S = Image.new('RGB', (w * cols, (h1 + h2 + 14) * -(-len(order) // cols))); d = ImageDraw.Draw(S)
for q, i in enumerate(order): x, y = q % cols * w, q // cols * (h1 + h2 + 14); S.paste(A[i][1].resize((w, h1)), (x, y + 12)); S.paste(B[P[i]][1].resize((w, h2)), (x, y + 12 + h1)); d.text((x + 2, y), f'{A[i][0]} / {B[P[i]][0]}  {s[i]:.0f}', fill=(255, 90, 90) if s[i] > 14 else (255, 255, 0))
S.save(out); print(k, 'PlayStation', n, 'ours', m, f'mean {np.mean(s):.1f} worst {max(s):.1f}', 'over 14:', sum(x > 14 for x in s))
