"""usage: cmp_dumps.py RUNS_DIR CLASS...   ring vs menu"""
import sys
P = [('stats', 2404), ('inventory', 0x1870), ('actor', 80), ('pose and animation', 0x704), ('model', 0x40)]
for c in sys.argv[2:]:
    a, b = (open(f'{sys.argv[1]}/c-{w}-{c}/dump.bin', 'rb').read() for w in ('ring', 'menu')); o = 0; r = []
    for n, s in P:
        x, y = a[o:o + s], b[o:o + s]; o += s; d = [i for i in range(min(len(x), len(y))) if x[i] != y[i]]
        r.append(f'{n}: ' + ('same' if not d else f'{len(d)} bytes differ at ' + ' '.join(f'{i:#x}({x[i]:02x}/{y[i]:02x})' for i in d[:14])))
    print('class', c, '|', ' | '.join(r))
