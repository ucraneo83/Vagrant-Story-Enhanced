"""A wider copy of a TrueType font: every outline and advance stretched sideways. The game's menu lettering is Asap Condensed at 1.18 times its width
(rood-boi's own match, ui_text.c), but the modern menus' text drawing has no stretch of its own. The font's licence (OFL, no reserved name) allows the copy.
usage: widen_font.py IN.ttf OUT.ttf FACTOR"""
import struct, sys
def widen(data, k):
    n = struct.unpack('>H', data[4:6])[0]; T = {}
    for i in range(n): tag, _, off, ln = struct.unpack('>4sLLL', data[12 + i * 16:28 + i * 16]); T[tag] = bytearray(data[off:off + ln])
    head, maxp = T[b'head'], T[b'maxp']; glyphs = struct.unpack('>H', maxp[4:6])[0]; long = struct.unpack('>h', head[50:52])[0]; w = lambda v: int(round(v * k)); g, out, loca = T[b'glyf'], bytearray(), [0]
    L = struct.unpack(f'>{glyphs + 1}L', T[b'loca'][:4 * glyphs + 4]) if long else [v * 2 for v in struct.unpack(f'>{glyphs + 1}H', T[b'loca'][:2 * glyphs + 2])]
    for i in range(glyphs):
        s = bytes(g[L[i]:L[i + 1]])
        if s:
            c, x0, y0, x1, y1 = struct.unpack('>5h', s[:10]); r = struct.pack('>5h', c, w(x0), y0, w(x1), y1); p = 10
            if c >= 0:
                ends = struct.unpack(f'>{c}H', s[p:p + 2 * c]); r += s[p:p + 2 * c] + b'\0\0'; p += 2 * c; p += 2 + struct.unpack('>H', s[p:p + 2])[0]; count = ends[-1] + 1 if c else 0; F = []
                while len(F) < count:
                    f = s[p]; p += 1; rep = 1
                    if f & 8: rep += s[p]; p += 1
                    F += [f] * rep
                axes = []
                for short, same in ((2, 16), (4, 32)):
                    v, A = 0, []
                    for f in F:
                        if f & short: v += s[p] if f & same else -s[p]; p += 1
                        elif not f & same: v += struct.unpack('>h', s[p:p + 2])[0]; p += 2
                        A.append(v)
                    axes.append(A)
                X, Y = [w(v) for v in axes[0]], axes[1]; r += bytes(f & 1 for f in F)
                for A in (X, Y): r += b''.join(struct.pack('>h', b - a) for a, b in zip([0] + A[:-1], A))
            else:
                while True:
                    f, idx = struct.unpack('>HH', s[p:p + 4]); p += 4; q = 4 if f & 1 else 2; a, b = struct.unpack('>hh' if f & 1 else '>bb', s[p:p + q]); p += q
                    a = w(a) if f & 2 else a; m = 2 if f & 8 else 4 if f & 64 else 8 if f & 128 else 0; r += struct.pack('>HHhh', (f | 1) & ~0x100, idx, a, b) + s[p:p + m]; p += m
                    if not f & 32: break
            s = r + b'\0' * (-len(r) % 4)
        out += s; loca.append(len(out))
    T[b'glyf'], T[b'loca'] = out, bytearray(struct.pack(f'>{glyphs + 1}L', *loca)); head[50:52] = b'\0\1'; head[36:38] = struct.pack('>h', w(struct.unpack('>h', head[36:38])[0])); head[40:42] = struct.pack('>h', w(struct.unpack('>h', head[40:42])[0]))
    hh, hm = T[b'hhea'], T[b'hmtx']; m = struct.unpack('>H', hh[34:36])[0]; hh[10:12] = struct.pack('>H', w(struct.unpack('>H', hh[10:12])[0]))
    for i in range(m): a, b = struct.unpack('>Hh', hm[4 * i:4 * i + 4]); hm[4 * i:4 * i + 4] = struct.pack('>Hh', w(a), w(b))
    for i in range(m * 4, len(hm) - 1, 2): hm[i:i + 2] = struct.pack('>h', w(struct.unpack('>h', hm[i:i + 2])[0]))
    cm = T[b'cmap']  # the space between words: a quarter of the size at least (the original's lettering has a full cell there)
    for i in range(struct.unpack('>H', cm[2:4])[0]):
        o = struct.unpack('>L', cm[8 + 8 * i:12 + 8 * i])[0]
        if struct.unpack('>H', cm[o:o + 2])[0] != 4: continue
        c = struct.unpack('>H', cm[o + 6:o + 8])[0] // 2; A = [struct.unpack(f'>{c}H', cm[o + 14 + 2 * (c * j + (j > 0)):o + 14 + 2 * (c * j + (j > 0) + c)]) for j in range(4)]
        for j in range(c):
            if A[1][j] <= 32 <= A[0][j]:
                g = 32 + A[2][j] & 0xFFFF if not A[3][j] else struct.unpack('>H', cm[o + 16 + 6 * c + 2 * j + A[3][j] + 2 * (32 - A[1][j]):][:2])[0]
                hm[4 * g:4 * g + 2] = struct.pack('>H', max(struct.unpack('>H', hm[4 * g:4 * g + 2])[0], struct.unpack('>H', head[18:20])[0] // 4))
        break
    keep = {t: bytes(d) for t, d in T.items() if t in (b'head', b'hhea', b'maxp', b'hmtx', b'cmap', b'glyf', b'loca', b'name', b'post', b'OS/2')}; n = len(keep); e = n.bit_length() - 1
    r = struct.pack('>LHHHH', 0x10000, n, 16 << e, e, n * 16 - (16 << e)); off = 12 + 16 * n; body = b''
    for t in sorted(keep): d = keep[t]; pad = d + b'\0' * (-len(d) % 4); r += struct.pack('>4sLLL', t, sum(struct.unpack(f'>{len(pad) // 4}L', pad)) & 0xFFFFFFFF, off + len(body), len(d)); body += pad
    return r + body
if __name__ == '__main__': open(sys.argv[2], 'wb').write(widen(open(sys.argv[1], 'rb').read(), float(sys.argv[3])))
