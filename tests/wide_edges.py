"""Looks for effects that stop at the old 4:3 borders of a wide picture: a jump in brightness exactly at those two columns, over much of the height.
usage: wide_edges.py FOLDER_OF_SCENES (pictures 1280 x 800)   prints the worst pictures: how much of the column jumps, against its neighbours"""
import sys, glob, os
from multiprocessing import Pool
import numpy as np
from PIL import Image
def one(f):
    a = np.asarray(Image.open(f).convert('RGB')).astype(int); h, w = a.shape[:2]; k = (h * 4 / 3) / w; best = (0, 0)
    d = np.abs(a[:, 4:] - a[:, :-4]).sum(2) > 24  # (over 4 columns)
    share = d.mean(0)
    for edge in (w * (1 - k) / 2, w * (1 + k) / 2):
        c = int(round(edge)) - 2; near = share[c - 5:c + 6].max(); away = np.r_[share[max(0, c - 40):c - 12], share[c + 13:c + 41]]; best = max(best, (near - np.percentile(away, 95), near))
    return best[0], best[1], f
if __name__ == '__main__':
    L = glob.glob(sys.argv[1] + '/*/f*.ppm')
    with Pool(6) as p: R = sorted(p.map(one, L, 8), reverse=True)
    print(len(L), 'pictures'); [print(f'{a:.2f} {b:.2f} {os.path.basename(os.path.dirname(f))} {os.path.basename(f)}') for a, b, f in R[:22]]
