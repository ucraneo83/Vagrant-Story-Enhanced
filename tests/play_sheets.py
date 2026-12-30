"""Puts the pictures of a playthrough (play_story.py with LOOK=handheld PICS=n) on numbered sheets to look at, and names those that are black, of one colour, or the same as the one before.
usage (WSL): play_sheets.py PICTURE_DIR OUT_DIR [FROM] [TO] [COLUMNS] [ROWS]"""
import sys, pathlib; from PIL import Image, ImageDraw, ImageStat, ImageChops
D, O = map(pathlib.Path, sys.argv[1:3]); lo, hi, C, R = [int(x) for x in sys.argv[3:7]] + [0, 99999, 5, 5][len(sys.argv[3:7]):]; O.mkdir(parents=True, exist_ok=True); W, H = 400, 250; L = [f for f in sorted([*D.glob('*.png'), *D.glob('*.ppm')]) if lo <= int(f.name[:4]) <= hi]; old = None; flat = []; same = []
for k in range(0, len(L), C * R):
    sh = Image.new('RGB', (C * W, R * (H + 14))); d = ImageDraw.Draw(sh)
    for j, f in enumerate(L[k:k + C * R]):
        im = Image.open(f).convert('RGB').resize((W, H)); x, y = j % C * W, j // C * (H + 14); sh.paste(im, (x, y + 14)); d.text((x + 3, y + 1), f.stem, fill='white')
        if max(ImageStat.Stat(im).stddev) < 3: flat.append(f.stem)
        if old and sum(ImageStat.Stat(ImageChops.difference(im, old)).mean) < .02: same.append(f.stem)
        old = im
    sh.save(O / f'sheet_{L[k].name[:4]}.png')
print(len(L), 'pictures; of one colour:', len(flat), flat[:60]); print('same as the one before:', len(same), same[:60])
