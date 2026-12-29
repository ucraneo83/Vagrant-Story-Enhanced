"""How much a filmed sequence flashes. For each folder of pictures (pc_openfilm.py): the biggest rise of red, green or blue from one picture to the next in any region a quarter
of the picture in size, and the flashes in the worst second (pairs of opposite swings of 10 % or more in linear light, over a quarter of the picture or more; 3 a second is the usual limit).
usage (WSL, numpy): flash_count.py FOLDER[:PREFIX] ... [least=N]   least: fails when the first folder has a smaller biggest rise than N (nothing flashed: the test would prove nothing)"""
import sys, pathlib, numpy as np
from concurrent.futures import ThreadPoolExecutor
def load(p):
    b = p.read_bytes(); h = b.split(b'\n', 3); w, H = map(int, h[1].split()); a = np.frombuffer(h[3], np.uint8, w * H * 3).reshape(H, w, 3)
    s = max(1, w // 160); a = a[:H // s * s, :w // s * s].reshape(H // s, s, -1, s, 3).mean((1, 3)); return a / 255   # rows, columns, red green blue
def rise(seq):
    H, W = seq[0].shape[:2]; best = (0, 0)
    for j in range(5):
        for i in range(8):
            cx, cy = (i + .5) / 8, (j + .5) / 5; b = np.s_[:, int(max(cy - .25, 0) * H):int(min(cy + .25, 1) * H), int(max(cx - .25, 0) * W):int(min(cx + .25, 1) * W)]
            d = np.diff(seq[b].mean((1, 2)), axis=0).max(1); best = max(best, (float(d.max()), int(d.argmax()) + 1))   # the colour that rises most
    return best
def flashes(seq, fps=60):
    lin = seq ** 2.2 @ np.array([.2126, .7152, .0722]); lo = lin[0].copy(); hi = lin[0].copy(); d = np.zeros_like(lo); ev = np.zeros(lin.shape, bool)
    for t in range(1, len(lin)):
        x = lin[t]; hi = np.maximum(hi, x); lo = np.minimum(lo, x); up = (x - lo >= .1) & (d <= 0) & (lo < .8); dn = (hi - x >= .1) & (d >= 0) & (x < .8); e = up | dn
        ev[t] = e; hi = np.where(e, x, hi); lo = np.where(e, x, lo); d = np.where(up, 1, np.where(dn, -1, d))
    c = np.concatenate([np.zeros((1,) + ev.shape[1:], int), np.cumsum(ev, 0)]); n = min(fps, len(lin)); return float(max(np.quantile(k, .75) for k in c[n:] - c[:-n])) / 2
if __name__ == '__main__':
    least = next((float(a[6:]) for a in sys.argv if a.startswith('least=')), None); out = []
    for a in (x for x in sys.argv[1:] if '=' not in x):
        d, _, pre = a.partition(':'); F = sorted(pathlib.Path(d).glob(pre + '*.ppm')); seq = np.array(list(ThreadPoolExecutor(2).map(load, F))); r = rise(seq); out.append(r[0])
        print(f'{a}: {len(F)} pictures, mean brightness {seq.mean():.3f}, biggest rise {r[0]:.3f} at picture {r[1]}, flashes in the worst second {flashes(seq):.1f}', flush=True)
    if least and out[0] < least: print('CHECK: nothing flashes in the first folder'); sys.exit(1)
