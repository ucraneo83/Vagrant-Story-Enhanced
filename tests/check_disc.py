"""What differs on the disc, by file, and is everything where the game looks for it? usage: check_disc.py ORIGINAL.bin NEW.bin LBA.txt"""
import sys, re
o, n = open(sys.argv[1], 'rb'), open(sys.argv[2], 'rb'); S = 2352
files = [(int(m[3]), int(m[2]), m[1]) for m in re.finditer(r'(?:File|XA|STR|Mixed)\s*\|(\S+)\s*\|(\d+)\s*\|(\d+)', open(sys.argv[3]).read())]; files.sort()
import bisect; starts = [f[0] for f in files]; diff = {}; k = 0; total = 0
while True:
    a, b = o.read(S * 4096), n.read(S * 4096)
    if not a and not b: break
    assert len(a) == len(b), 'different disc length'
    if a != b:
        for i in range(0, len(a), S):
            if a[i:i + S] != b[i:i + S]:
                s = k + i // S; j = bisect.bisect_right(starts, s) - 1; f = files[j] if j >= 0 and s < files[j][0] + files[j][1] else None
                diff.setdefault(f[2] if f else 'filler or directory', []).append(s); total += 1
    k += len(a) // S
print(f'{k} sectors, {total} differ:'); [print(f'  {a:22} {len(b):4} sectors, {b[0]}-{b[-1]}') for a, b in diff.items()]
o.seek(1093 * S + 24); print('  original sectors 1093-1099 empty:', all(not any((o.seek(s * S + 24), o.read(2048))[1]) for s in range(1093, 1100)))
n.seek(1093 * S + 24); h = n.read(16); o.seek(1100 * S + 24); print('  battle program starts at 1093:', h == o.read(16))
