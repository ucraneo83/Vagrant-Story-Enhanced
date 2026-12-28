"""Contact sheet of the pictures of pc_scenes.py. usage: pc_sheet.py OUT.png COLUMNS WIDTH FILE..."""
import sys, pathlib
from PIL import Image, ImageDraw
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = sys.argv[4:]; ims = []
for f in L:
    im = Image.open(f).convert('RGB'); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((3, 2), pathlib.Path(f).parent.parent.name[7:11] + ' ' + pathlib.Path(f).stem, fill=(255, 255, 0), stroke_width=1, stroke_fill=(0, 0, 0)); ims.append(im)
h = max(i.height for i in ims); s = Image.new('RGB', (cols * w, -(-len(ims) // cols) * h))
for k, i in enumerate(ims): s.paste(i, (k % cols * w, k // cols * h))
s.save(out); print(out, s.size)
