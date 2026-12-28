"""All real door destinations on the disc. usage: doors.py DATA_DIR LBAS_H -> dict (zone,map) -> 6 raw bytes 0,1,5,6,7 of a door leading there"""
import sys, re, glob, struct, os
def load(D, H):
    lba = {int(v): n for n, v in re.findall(r'VS_(MAP\d+)_MPD_LBA (\d+)', open(H).read())}; out = {}; foes = {}
    for f in glob.glob(D + '/MAP/ZONE*.ZND'):
        z = int(re.search(r'ZONE(\d+)', f)[1]); b = open(f, 'rb').read()
        if len(b) < 32: continue
        mo, ml = struct.unpack_from('<2I', b)
        for j in range(ml // 8):
            nm = lba.get(struct.unpack_from('<I', b, mo + 8 * j)[0])
            if not nm: continue
            d = open(f'{D}/MAP/{nm}.MPD', 'rb').read(); ro, rl = struct.unpack_from('<2I', d); foes[z, j] = struct.unpack_from('<I', d, 36)[0] // 0x28
            if rl < 96: continue
            L = struct.unpack_from('<24I', d, ro); o = ro + 96 + sum(L[:3])
            for k in range(L[3] // 12): r = d[o + 12 * k:o + 12 * k + 12]; out.setdefault((r[0], r[1]), r)
    return out, foes
if __name__ == '__main__':
    d, foes = load(sys.argv[1], sys.argv[2]); print(len(d), 'destinations'); 
    pick = sorted((k for k in d if k in foes and foes[k] and k[0] != 9), key=lambda k: (k[0], -foes[k])); seen = []
    for k in pick:
        if k[0] not in [q[0] for q in seen]: seen.append(k)
    print(' '.join(f'{z}:{m}:' + '.'.join(str(d[z, m][i]) for i in (0, 1, 5, 6, 7)) for z, m in seen))
