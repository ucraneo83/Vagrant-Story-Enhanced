"""Every chain length x every press moment through the game's own input function, stock vs enhanced.
usage: test_chain.py RAM ENHANCED.PRG RENDER_ADDR"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mips
ram, prg, RENDER = open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read(), int(sys.argv[3], 16); NEW = [0, 1, 2, 3, 4, 6, 6, 8, 10, 10, 10]
orig = open(os.path.expanduser('~/vs/rood-reverse/data/BATTLE/BATTLE.PRG'), 'rb').read(); e = bytearray(ram)
for i, b in enumerate(prg):
    if i >= len(orig) or b != orig[i]: e[0x68800 + i] = b
cpus = mips.Cpu(ram), mips.Cpu(e); state = {}
for c in cpus:
    c.stubs = {0x800BEBF4: lambda s: state['flag'], 0x80078828: lambda s: 1, 0x80096FF0: lambda s: state.__setitem__('cue', s.r[4]), RENDER: lambda s: state.__setitem__('msg', s.r[4])}
# every other call the function makes (effects, sound, camera) is skipped; only its own code and the new code run
for i in range(0x80078AB4, 0x800792E4, 4):
    w, = struct.unpack_from('<I', ram, i & 0x1FFFFF)
    if w >> 26 == 3:
        for c in cpus: c.stubs.setdefault(0x80000000 | (w & 0x3FFFFFF) << 2, lambda s: 0)
D = struct.unpack_from('<I', ram, 0xF19CC)[0]; WIN = 100
def press(c, chain, off, flag, foe, action, vpf, button=0x20):
    w = lambda f, a, v: struct.pack_into(f, c.m, a & 0x1FFFFF, v); state.update(flag=flag, cue=None, msg=None); s3 = D + 2132 + 2124 * (chain & 3)
    w('<I', D, chain); w('<H', D + 11272, WIN + off); w('<H', D + 11274, WIN); c.put(D + 11266, bytes(6))
    c.put(s3, bytes(160)); w('<H', s3, action); w('B', s3 + 4, 2 if foe else 0); w('<H', s3 + 74, 1); w('B', s3 + 76, 0 if foe else 2)
    w('<I', 0x8005E1D0, button); w('<I', 0x8005E24C, vpf); c.put(0x80060020 + 12, bytes([22, 24, 0, 0, 40, 43, 0, 0]))
    c.call(0x80078AB4); return c.m[(D + 11269) & 0x1FFFFF], state['cue'], state['msg']
def stockwin(ch, flag, foe, action): return max(2, (8 if flag else 10) + (4 if foe and action >= 54 else 0) - ch // 3)
bad = n = 0
for vpf in (2, 4):
    for flag in (0, 1):
        for foe, action in ((0, 1), (0, 60), (1, 1), (1, 60)):
            for ch in range(0, 41):
                m0 = stockwin(ch, flag, foe, action); m1 = m0 if foe else NEW[m0]
                for off in range(-16, 25, vpf):
                    for c, m in zip(cpus, (m0, m1)):
                        ok, cue, msg = press(c, ch, off, flag, foe, action, vpf); n += 1
                        want = (2 if foe else 1) if 0 < off <= m else 0
                        if ok != want or (off == -2 * vpf and cue != m * 2 // vpf):
                            bad += 1
                            if bad < 6: print('BAD', 'enh' if c is cpus[1] else 'stock', dict(vpf=vpf, flag=flag, foe=foe, action=action, chain=ch, off=off, got=ok, want=want, cue=cue, m=m))
print(f'{n - bad} of {n} presses correct')
print('accepted 1/30 s steps by links already made (first Easy, then Normal):')
for flag in (0, 1):
    rows = [[sum(press(c, ch, o, flag, 0, 1, 2)[0] == 1 for o in range(-16, 25, 2)) for ch in range(0, 27)] for c in cpus]
    print('  links   ', *(f'{c:2}' for c in range(0, 27))); print('  stock   ', *(f'{x:2}' for x in rows[0])); print('  enhanced', *(f'{x:2}' for x in rows[1])); print(f'  total {sum(rows[0])} -> {sum(rows[1])} = +{100 * sum(rows[1]) / sum(rows[0]) - 100:.0f}%')
sys.exit(bad > 0)
