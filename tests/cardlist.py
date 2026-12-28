"""usage: cardlist.py CARD...   lists the files of memory card images and checks each Vagrant Story save's own checksums"""
import sys
def xor(b):
    c = 0
    for x in b: c ^= x
    return c
for path in sys.argv[1:]:
    d = open(path, 'rb').read(); out = []; free = sum(d[128 * i] & 0xF0 == 0xA0 for i in range(1, 16))
    for i in range(1, 16):
        e = d[128 * i:128 * i + 128]
        if e[0] != 0x51: continue
        chain, k = [], i
        while True:
            chain.append(k); n = int.from_bytes(d[128 * k + 8:128 * k + 10], 'little')
            if n == 0xFFFF or len(chain) > 15: break
            k = n + 1
        s = bytearray(b''.join(d[8192 * b:8192 * (b + 1)] for b in chain)[:23552]); key = int.from_bytes(s[0x180:0x184], 'little')
        for j in range(0x184, 23552): key = key * 0x19660D & 0xFFFFFFFF; s[j] = (s[j] - (key >> 24)) & 255
        bad = [p for p in range(92) if (xor(s[256 * p:256 * p + 256]) != s[0x1A4 + p] if p != 1 else xor(s[256:512]) != 0)]
        out.append(f"{e[10:31].split(bytes(1))[0].decode()} blocks {chain} {'VALID' if not bad else f'DAMAGED ({len(bad)} of 92 parts)'} save no. {int.from_bytes(s[0x194:0x196], 'little')} generation {int.from_bytes(s[0x188:0x18C], 'little')}")
    print(path.split('/')[-3] if 'home' in path else path.split('/')[-1], '| free blocks', free, '|', '; '.join(out) or 'no files')
