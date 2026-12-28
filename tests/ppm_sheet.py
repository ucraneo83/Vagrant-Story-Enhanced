"""usage: ppm_sheet.py OUT.png COLUMNS PICTURE..."""
import sys
from PIL import Image, ImageDraw
ims = [Image.open(x).convert('RGB') for x in sys.argv[3:]]; n = int(sys.argv[2]); w, h = 640, 480; s = Image.new('RGB', (w * min(n, len(ims)), h * ((len(ims) + n - 1) // n)))
for k, i in enumerate(ims): s.paste(i.resize((w, h)), ((k % n) * w, (k // n) * h)); ImageDraw.Draw(s).text(((k % n) * w + 6, (k // n) * h + 4), sys.argv[3 + k].split('/')[-1], fill=(255, 255, 0))
s.save(sys.argv[1]); print(s.size, ims[0].size)
