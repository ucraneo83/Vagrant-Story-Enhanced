"""Rain in the outer parts of the wide picture (documentation/43): how many falling drops the game decides to draw, at 4:3 and at 16:9; the camera and the drops are the same, so 16:9 must draw more. usage (WSL): [VSE_EXE=... VSE_NM=...] pc_rain.py CARD PORT"""
import sys, struct, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
def count(A, port):
    g = P.start(f'rain{A[0]}{port}', card=sys.argv[1], port=port, fast=True, env={'ROOD_SCALE': '1', 'ROOD_RENDERER': 'null', 'ROOD_WIDESCREEN': A}); g.sock.settimeout(60)
    NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; rd = lambda a, n: bytes(g.read(a, n)); drawn = seen = 0
    try:
        g.wait_title(timeout=100); g.pause(); g.press('start', vsyncs=4, settle=90)
        for _ in range(2): g.press('circle', vsyncs=3, settle=90)
        g.run(500); g.call('room_goto', zone=25, room=4, enemies=False); g.run(500); g.call('weather', kind=1); base = int.from_bytes(rd(NM['vs_field_weatherParticles'], 8), 'little'); print('wind', struct.unpack('<10h', rd(NM['vs_field_weatherParameters'], 20)))
        for _ in range(150):
            g.write(NM['vs_field_weatherParameters'], struct.pack('<3h', 0, 48, -21))   # (falling, as the scripts of the rainy scenes set it)
            g.write(NM['vs_field_weatherParticleCount'], rd(NM['vs_field_weatherParticleCapacity'], 2)); g.run(3); n, = struct.unpack('<h', rd(NM['vs_field_weatherParticleCount'], 2)); b = rd(base, 16 * n)
            seen += n; drawn += sum(b[16 * i + 12] == 0 and b[16 * i + 14] == 0 for i in range(n))
    finally: P.finish(g)
    print(A, 'drops', seen, 'drawn', drawn, flush=True); return drawn / max(seen, 1)
a, b = count('4:3', int(sys.argv[2])), count('16:9', int(sys.argv[2]) + 1); ok = a > 0 and b > a * 1.1; print(f'share drawn {a:.3f} at 4:3, {b:.3f} at 16:9', 'all as expected' if ok else 'WRONG')
