"""Turn the raw screenshots of one or more runs into a labelled contact sheet.
usage: sheet.py OUT.png RUN_DIR [RUN_DIR...]   (one row block per run)"""
import sys, re, glob, os
import numpy as np
from PIL import Image, ImageDraw
def load(p):
    f, w, h, b = map(int, re.search(r'f(\d+)_(\d+)x(\d+)_(\d+)\.raw$', p).groups())
    d = open(p, 'rb').read()
    if w * h == 0: return f, Image.new('RGB', (320, 240))
    if len(d) >= w * h * 3:
        im = np.frombuffer(d, 'u1', w * h * 3).reshape(h, w, 3)
    else:
        v = np.frombuffer(d, '<u2', w * h).reshape(h, w).astype(int)
        im = np.stack([(v >> s & 31) * 255 // 31 for s in (0, 5, 10)], -1).astype('u1')
    return f, Image.fromarray(im, 'RGB').resize((320, 240))
out, dirs = sys.argv[1], sys.argv[2:]
runs = [[load(p) for p in sorted(glob.glob(d + '/f*.raw'))] for d in dirs]
cols = 6; rows = [-(-len(r) // cols) for r in runs]
sheet = Image.new('RGB', (cols * 324, sum(rows) * 256), (40, 40, 40)); dr = ImageDraw.Draw(sheet); y0 = 0
for d, r, n in zip(dirs, runs, rows):
    for i, (f, im) in enumerate(r):
        x, y = i % cols * 324, y0 + i // cols * 256
        sheet.paste(im, (x, y + 14)); dr.text((x + 2, y), f'{os.path.basename(d)}  frame {f}', fill=(255, 255, 0))
    y0 += n * 256
sheet.save(out); print(out, sheet.size)
