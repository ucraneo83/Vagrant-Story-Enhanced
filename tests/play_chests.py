"""Every chest of the game from the rooms on the disc: treasure chest or storage container, how it is locked, and whether the playthroughs (visited.json) opened it. usage (WSL): play_chests.py"""
import sys, re, struct, glob, pathlib, json
D = pathlib.Path.home() / 'vs/enh/data'; R = pathlib.Path.home() / 'vs/pc/rood-boi'; V = json.loads((pathlib.Path.home() / 'vs/play/visited.json').read_text())
h = next(p for p in R.rglob('*.h') if 'third_party' not in str(p) and '_MPD_LBA ' in p.read_text(errors='replace')); lba = {int(v): n for n, v in re.findall(r'VS_(MAP\d+)_MPD_LBA (\d+)', h.read_text())}
out = []
for f in sorted(glob.glob(str(D / 'MAP/ZONE*.ZND'))):
    z = int(re.search(r'ZONE(\d+)', f)[1]); b = open(f, 'rb').read()
    if len(b) < 32: continue
    mo, ml = struct.unpack_from('<2I', b)
    for j in range(ml // 8):
        nm = lba.get(struct.unpack_from('<I', b, mo + 8 * j)[0])
        if not nm: continue
        d = (D / 'MAP' / f'{nm}.MPD').read_bytes(); so, sl = struct.unpack_from('<2I', d, 0); L = struct.unpack_from('<24I', d, so); a = so + 96 + sum(L[:18]); n = L[18]
        if sl < 100 or not n or n < 20 or sum(L) > sl: continue
        v = struct.unpack_from('<10h', d, a); out.append((f'{z}/{j}', v, V.get(f'{z}/{j}', {}).get('chest', '-')))
print(len(out), 'rooms with a chest'); K = {0: 'open', 1: 'key', 2: 'magic', 3: 'sigil'}
for k, v, c in out: print(k, 'tile', v[0], v[1], K.get(v[6], v[6]), v[7], 'CONTAINER' if v[8] >= 64 else f'chest no {v[8]}', '|', c)
