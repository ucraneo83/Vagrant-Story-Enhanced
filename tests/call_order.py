"""Finds places where the port calls the game's functions in another order than the PlayStation's machine code (an evaluation order taken from the PC compiler).
usage (WSL): call_order.py RAM.bin   (2 MB of main memory while the battle program runs)"""
import re, sys, struct, pathlib
R = pathlib.Path.home() / 'vs/pc/rood-boi'; ram = open(sys.argv[1], 'rb').read(); T = (R / 'game/ownership.toml').read_text()
A = {}  # address -> name (the first given)
Z = {}  # name -> zig file
for m in re.finditer(r'addr = (0x[0-9A-Fa-f]+), name = "(\w+)"(?:, zig = "([\w.]+)")?', T):
    A.setdefault(int(m[1], 16), m[2])
    if m[3]: Z[m[2]] = m[3]
N = {n: a for a, n in A.items()}; order = sorted(A); w = lambda a: struct.unpack_from('<I', ram, a & 0x1FFFFF)[0]
def mips(a):
    i = order.index(a); end = order[i + 1] if i + 1 < len(order) else a + 4096; out = []; p = a; br = 0
    while p < min(end, a + 8192):
        x = w(p); op = x >> 26
        if op == 3: out.append(A.get((p & 0xF0000000) | (x & 0x3FFFFFF) << 2, '?'))
        if op in (4, 5, 6, 7, 1, 2) or (op == 0 and x & 63 == 8 and x >> 21 & 31 != 31): br += 1
        if op == 0 and x & 63 == 8 and x >> 21 & 31 == 31: break
        p += 4
    return out, br
def calls(body):
    """names of the game's functions called, each after the calls in its arguments"""
    out, stack = [], []; i = 0
    for m in re.finditer(r'(?:\bc\.|@import\("(\w+)\.zig"\)\.|\b)(\w+)\(|\(|\)', body):
        t = m[0]
        if t == ')':
            if stack: n = stack.pop(); n and out.append(n)
        else: stack.append(m[2] if m[2] in N else None)
    return out
n = 0; same = 0
for name, z in sorted(Z.items()):
    f = R / 'game/battle' / (z.split('.')[0] + '.zig')
    if name not in N or not f.exists() or not 0x80010000 <= N[name] < 0x80110000: continue
    s = re.sub(r'//[^\n]*', '', f.read_text()); m = re.search(r'\bfn ' + z.split('.')[-1] + r'\(', s)
    if not m: continue
    i = s.index('{', m.end()); d = 0
    for j in range(i, len(s)):
        d += {'{': 1, '}': -1}.get(s[j], 0)
        if d == 0: break
    mine = calls(s[i:j]); his, br = mips(N[name]); his = [x for x in his if x in mine]; mine2 = [x for x in mine if x in his]
    if sorted(his) != sorted(mine2) or len(his) < 2: continue
    n += 1
    if his == mine2: same += 1; continue
    k = next(q for q in range(len(his)) if his[q] != mine2[q]); print(f'{name} branches {br}: at {k}: PlayStation {his[k:k + 4]}  port {mine2[k:k + 4]}')
print(n, 'functions with the same calls;', same, 'in the same order')
