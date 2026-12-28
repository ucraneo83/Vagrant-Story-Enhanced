"""Processor timing traps in the code we add: a loaded register used by the very next instruction (the real console still sees the old value), also across
branches and calls; HI/LO rewritten too soon after mflo/mfhi; branches in delay slots. usage: hazards.py BATTLE.PRG STOCK_BATTLE.PRG [END_ADDR]"""
import sys, struct
new, old = open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read(); BASE, TAIL = 0x80068800, 0x800F6000; END = int(sys.argv[3], 16)
W = lambda a: struct.unpack_from('<I', new, a - BASE)[0]
R = 'zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split()
def loads(w): o = w >> 26; return (w >> 16 & 31) if 0x20 <= o <= 0x26 else (w >> 16 & 31) if o in (0x10, 0x12) and w >> 21 & 31 in (0, 2) else 0
def uses(w):
    o, s, t, f = w >> 26, w >> 21 & 31, w >> 16 & 31, w & 63
    if o == 0: return {t} if f in (0, 2, 3) else {s} if f in (8, 9, 0x11, 0x13) else set() if f in (0x10, 0x12, 0xC, 0xD) else {s, t}
    if o in (2, 3, 0xF): return set()
    if o in (4, 5): return {s, t}
    if o in (0x22, 0x26): return {s}                      # lwl/lwr may follow each other
    if o >= 0x28 and o < 0x30: return {s, t}
    if o in (0x10, 0x12): return {t} if s in (4, 6) else set()
    return {s}
def target(a, w):
    o = w >> 26
    if o in (2, 3): return (a & 0xF0000000) | (w & 0x3FFFFFF) << 2
    if o in (4, 5, 6, 7) or o == 1: return a + 4 + (struct.unpack('<h', struct.pack('<H', w & 0xFFFF))[0] << 2)
def isbranch(w): return target(0x80000000, w) is not None or (w >> 26 == 0 and w & 63 in (8, 9))
bad = 0; spots = set(range(TAIL, END, 4)) | {a for a in range(BASE, 0x800F5920, 4) if new[a - BASE:a - BASE + 4] != old[a - BASE:a - BASE + 4]}
for a in sorted(spots | {x - 4 for x in spots if x - 4 >= BASE}):
    w = W(a); r = loads(w); nxt = [a + 4]
    if a - 4 >= BASE and isbranch(W(a - 4)):              # a load in a delay slot: the next instruction is at the target (and after the slot)
        t = target(a - 4, W(a - 4)); nxt = [t] if t and W(a - 4) >> 26 in (2, 3) else [x for x in (t, a + 4) if x]
    for n in nxt:
        if r and BASE <= n < BASE + len(new) - 3 and r in uses(W(n)): bad += 1; print(f'LOAD {a:08x} {w:08x} loads {R[r]}, used at {n:08x} {W(n):08x}')
    if w >> 26 == 0 and w & 63 in (0x10, 0x12):
        for n in (a + 4, a + 8):
            if W(n) >> 26 == 0 and W(n) & 63 in range(0x18, 0x1C): bad += 1; print(f'HILO {a:08x} then {n:08x} {W(n):08x}')
    if isbranch(w) and isbranch(W(a + 4)) and a in spots: bad += 1; print(f'BRANCH in delay slot {a:08x}')
print('instructions checked', len(spots), 'traps', bad)
