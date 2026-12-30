"""Lays the pictures of tests/spots_pc.py and tests/scene_spots.lua side by side. usage (WSL): spots_sheet.py PC_DIR RUN_DIR OUT.png [NUMBER ...]"""
import sys, re, pathlib, numpy as np; from PIL import Image, ImageDraw
A, B = map(pathlib.Path, sys.argv[1:3]); want = set(map(int, sys.argv[4:])); tag = {}
for l in open(B / 'log.txt', errors='replace'):
    m = re.match(r'@(\d+) .*shot s(\d+)_(\d+)', l)
    if m: tag[f'{m[2]}_{m[3]}'] = int(m[1])
raw = {int(re.match(r'f(\d+)', f.name)[1]): f for f in B.glob('f*.raw')}
def psx(k):
    f = raw.get(tag.get(k, -1))
    if not f: return None
    w, h = map(int, f.stem.split('_')[1].split('x')); b = f.read_bytes()
    if len(b) >= w * h * 3: return Image.frombytes('RGB', (w, h), b[:w * h * 3])
    v = np.frombuffer(b, '<u2', w * h).reshape(h, w).astype(int); return Image.fromarray(np.stack([(v >> x & 31) * 255 // 31 for x in (0, 5, 10)], -1).astype('u1'), 'RGB')
L = [f for f in sorted(A.glob('*.png')) if not want or int(f.stem[:3]) in want]; W, H, C = 300, 188, 6; o = Image.new('RGB', (C * W, -(-len(L) // C) * 2 * (H + 12))); d = ImageDraw.Draw(o); miss = 0
for i, f in enumerate(L):
    p = psx(f.stem); miss += p is None
    for j, im in enumerate((p, Image.open(f).convert('RGB'))):
        x, y = i % C * W, (i // C * 2 + j) * (H + 12); d.text((x + 2, y), f"{f.stem} {('PlayStation', 'ours')[j]}", fill='white')
        if im: o.paste(im.resize((W, H)), (x, y + 12))
o.save(sys.argv[3]); print(len(L), 'pairs,', miss, 'without a PlayStation picture')
