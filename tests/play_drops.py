"""Where the game's keys and sigils come from as things a placed foe drops: read from the rooms on the disc. usage (WSL): play_drops.py [LOWEST_ID] [HIGHEST_ID]   (also writes ~/vs/play/drops.json for play_story.py)"""
import sys, json, re, struct, glob, pathlib, collections
D = pathlib.Path.home() / 'vs/enh/data'; R = pathlib.Path.home() / 'vs/pc/rood-boi'; lo, hi = (int(x) for x in (sys.argv[1:3] + ['458', '495'][len(sys.argv[1:3]):]))
h = next(p for p in R.rglob('*.h') if 'third_party' not in str(p) and '_MPD_LBA ' in p.read_text(errors='replace')); lba = {int(v): n for n, v in re.findall(r'VS_(MAP\d+)_MPD_LBA (\d+)', h.read_text())}
at = collections.Counter(); found = collections.defaultdict(list)
for f in sorted(glob.glob(str(D / 'MAP/ZONE*.ZND'))):
    z = int(re.search(r'ZONE(\d+)', f)[1]); b = open(f, 'rb').read()
    if len(b) < 32: continue
    mo, ml = struct.unpack_from('<2I', b)
    for j in range(ml // 8):
        nm = lba.get(struct.unpack_from('<I', b, mo + 8 * j)[0])
        if not nm: continue
        d = (D / 'MAP' / f'{nm}.MPD').read_bytes(); po, pl = struct.unpack_from('<II', d, 32)
        for k in range(pl // 0x28):
            e = d[po + 0x28 * k:po + 0x28 * k + 0x28]
            for o in range(0, 0x27):
                v = struct.unpack_from('<H', e, o)[0]
                if lo <= v <= hi: at[o] += 1; found[v].append((f'{z}/{j}', k, hex(o), e.hex()))
print('offsets of such values in the record:', at.most_common(6)); o = hex(at.most_common(1)[0][0]) if at else None
for v in sorted(found):
    r = [(a, k) for a, k, p, _ in found[v] if p == o]
    if r: print(v, hex(v), r[:10])
(pathlib.Path.home() / 'vs/play/drops.json').write_text(json.dumps({v: found[v][0][0] for v in sorted(found) if found[v][0][2] == o}))
