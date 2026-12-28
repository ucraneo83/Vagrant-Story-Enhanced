"""Tiny R3000 interpreter: runs the game's own functions on a RAM dump. No BIOS, GTE or hardware."""
import struct
M = 0xFFFFFFFF
def sx(v, b=16): return v - (1 << b) if v >> (b - 1) & 1 else v
class Cpu:
    STOP = 0x80000008
    def __init__(s, ram): s.m = bytearray(ram); s.stubs = {}; s.n = 0; s.dec = {}
    def w(s, a): return struct.unpack_from('<I', s.m, a & 0x1FFFFF)[0]
    def put(s, a, b): s.m[a & 0x1FFFFF:(a & 0x1FFFFF) + len(b)] = b
    def call(s, pc, *args, limit=200000):
        """call(address, a0, a1, a2, a3, stack...) -> v0"""
        r = s.r = [0] * 32; r[29] = 0x801F8000; r[31] = s.STOP; hi = lo = 0; m = s.m
        for i, a in enumerate(args):
            if i < 4: r[4 + i] = a & M
            else: struct.pack_into('<I', m, (r[29] + 4 * i) & 0x1FFFFF, a & M)
        npc = pc + 4; cnt = 0
        while pc != s.STOP:
            if pc in s.stubs:
                r[2] = (s.stubs[pc](s) or 0) & M; pc = r[31]; npc = pc + 4; continue
            cnt += 1
            if cnt > limit: raise RuntimeError('too long at %#x' % pc)
            d = s.dec.get(pc)
            if d is None:
                i = struct.unpack_from('<I', m, pc & 0x1FFFFF)[0]
                d = s.dec[pc] = (i >> 26, i >> 21 & 31, i >> 16 & 31, i >> 11 & 31, i >> 6 & 31, i & 63, i & 0xFFFF, sx(i & 0xFFFF), i & 0x3FFFFFF)
            op, rs, rt, rd, sa, fn, im, si, tg = d; cur = pc; pc = npc; npc = pc + 4; a = r[rs]; b = r[rt]
            if op == 0:
                if fn == 0: v = b << sa & M
                elif fn == 2: v = b >> sa
                elif fn == 3: v = sx(b, 32) >> sa & M
                elif fn == 4: v = b << (a & 31) & M
                elif fn == 6: v = b >> (a & 31)
                elif fn == 7: v = sx(b, 32) >> (a & 31) & M
                elif fn == 8: npc = a; continue
                elif fn == 9: v = cur + 8; npc = a
                elif fn == 16: v = hi
                elif fn == 18: v = lo
                elif fn == 24: p = sx(a, 32) * sx(b, 32); lo = p & M; hi = p >> 32 & M; continue
                elif fn == 25: p = a * b; lo = p & M; hi = p >> 32; continue
                elif fn == 26:
                    x, y = sx(a, 32), sx(b, 32)
                    if y: q = abs(x) // abs(y); q = q if (x < 0) == (y < 0) else -q; lo = q & M; hi = (x - q * y) & M
                    continue
                elif fn == 27:
                    if b: lo, hi = divmod(a, b)
                    continue
                elif fn == 13: raise RuntimeError('break at %#x' % cur)
                elif fn in (32, 33): v = a + b & M
                elif fn in (34, 35): v = a - b & M
                elif fn == 36: v = a & b
                elif fn == 37: v = a | b
                elif fn == 38: v = a ^ b
                elif fn == 39: v = ~(a | b) & M
                elif fn == 42: v = int(sx(a, 32) < sx(b, 32))
                elif fn == 43: v = int(a < b)
                else: raise RuntimeError('fn %d at %#x' % (fn, cur))
                if rd: r[rd] = v
            elif op == 1:
                neg = a >> 31
                if rt & 16: r[31] = cur + 8
                if neg != (rt & 1): npc = cur + 4 + si * 4
            elif op in (2, 3):
                if op == 3: r[31] = cur + 8
                npc = cur & 0xF0000000 | tg << 2
            elif op == 4: npc = cur + 4 + si * 4 if a == b else npc
            elif op == 5: npc = cur + 4 + si * 4 if a != b else npc
            elif op == 6: npc = cur + 4 + si * 4 if a == 0 or a >> 31 else npc
            elif op == 7: npc = cur + 4 + si * 4 if a and not a >> 31 else npc
            elif op < 16:
                v = (a + si & M if op < 10 else int(sx(a, 32) < si) if op == 10 else int(a < (si & M)) if op == 11 else a & im if op == 12 else a | im if op == 13 else a ^ im if op == 14 else im << 16)
                if rt: r[rt] = v
            else:
                p = a + si & 0x1FFFFF
                if op == 32: v = sx(m[p], 8) & M
                elif op == 33: v = sx(m[p] | m[p + 1] << 8) & M
                elif op == 35: v = struct.unpack_from('<I', m, p)[0]
                elif op == 36: v = m[p]
                elif op == 37: v = m[p] | m[p + 1] << 8
                elif op in (34, 38):
                    k = p & 3; x = struct.unpack_from('<I', m, p & ~3)[0]
                    v = (x << 8 * (3 - k) | b & (1 << 8 * (3 - k)) - 1) & M if op == 34 else x >> 8 * k | b & ~(M >> 8 * k) & M
                elif op == 40: m[p] = b & 255; continue
                elif op == 41: m[p] = b & 255; m[p + 1] = b >> 8 & 255; continue
                elif op == 43: struct.pack_into('<I', m, p, b); continue
                elif op in (42, 46):
                    k = p & 3; x = struct.unpack_from('<I', m, p & ~3)[0]
                    v = (x & ~(M >> 8 * (3 - k)) & M | b >> 8 * (3 - k)) if op == 42 else (x & (1 << 8 * k) - 1 | b << 8 * k) & M
                    struct.pack_into('<I', m, p & ~3, v); continue
                else: raise RuntimeError('op %d at %#x' % (op, cur))
                if rt: r[rt] = v    # load delay is not modelled: compiler output never depends on it
        s.n += cnt; return r[2]
