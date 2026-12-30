"""The arrow to a foe out of sight belongs at the edge of the picture as it is, in wide screen too (documentation/43). The camera goes round Ashley and a foe near him, who carries the marker the game gives a foe
that acts (kind 4: an icon while he can be seen, else the arrow at the edge); read is what the game decided to draw. usage (WSL): pc_wide.py CARD PORT 4:3|16:10|16:9"""
import sys, struct, pathlib, time, math; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
A = sys.argv[3]; g = P.start(f"wide{A.replace(':', 'x')}", card=sys.argv[1], port=int(sys.argv[2]), fast=True, env={'ROOD_SCALE': '1', 'ROOD_RENDERER': 'null', 'ROOD_WIDESCREEN': A}); g.sock.settimeout(60); bad = 0
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; lo, hi = {'4:3': (0, 320), '16:10': (-33, 353), '16:9': (-54, 374)}[A]
def check(what, ok): global bad; bad += not ok; print(what, 'ok' if ok else 'WRONG', flush=True)
try:
    g.wait_title(timeout=100); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(500); g.call('room_goto', zone=9, room=3, enemies=True, cell=[2, 0, 14, 0]); g.run(700); st = g.state(); p = st['player']; foe = next(a['slot'] for a in st['actors'] if a['slot']); base = f'vs_actors_actorRecords[{foe}]->instance.position.v'; seen, arrows, far = [], [], []
    rd = lambda a, n: bytes(g.read(a, n)); q = rd(NM['vs_battle_roomData'], 296); R, = struct.unpack('<Q', q[112:120]); w, h, o = struct.unpack('<3h', rd(R, 6)); n = w * h; col = rd(R, max(struct.unpack('<I', q[8:12])[0], 8 + 4 * n))
    def floor(x, z):                                           # (as play_lib.geo: the height of the middle of a tile, None without floor)
        c, = struct.unpack_from('<H', col, 8 + 2 * (z * w + x)); v = {col[8 + 4 * n + (c & 0x7ff) * 16 + j * 4 + i] for j in (1, 2) for i in (1, 2)}; v = v.pop() if len(v) == 1 else 0x80; H = (v + ((c & 0xf800) >> 9)) & 0x7f; return None if v & 0x80 or H == 0x7f else (o - 2 * H) * 8
    tiles = sorted((math.hypot(x * 128 + 64 - p['x'], z * 128 + 64 - p['z']), x * 128 + 64, floor(x, z), z * 128 + 64) for z in range(h) for x in range(w) if floor(x, z) is not None and abs(floor(x, z) - p['y']) < 200)
    tiles = [t for t in tiles if t[0] > 60]; tiles = [next((t for t in tiles if t[0] >= r), tiles[-1]) for r in (100, 180, 260, 340, 420, 520, 640, 800)]
    rec = lambda n: g.value(f'pc_emote_record.{n}')
    YAW = NM['vs_battle_cameraCurrentSpherical']; print('Ashley', [p[a] for a in 'xyz'], 'the foe on', [[int(v) for v in t] for t in tiles], flush=True)
    for _, *home in tiles:                                     # the foe stands on floor nearer and farther, and the camera goes round
        for k in range(48):
            for _ in range(2):
                for a, v in zip('xyz', home): g.store(base + a, int(v))
                g.write(YAW, struct.pack('<i', k * 4096 // 48)); g.write(NM['vs_battle_actorMarkers'] + foe, b'\x04'); g.run(3)
            d = rec('draw'); (seen if d == 1 else arrows if d == 2 else []).append((rec('x'), rec('y'), rec('direction'))); far += [(rec('x'), rec('y'), [int(v) for v in home], k * 4096 // 48)] if d == 1 and rec('x') > 318 else []
    xs = [x for x, y, _ in seen]; side = [x for x, y, d in arrows if d & 3]; print(A, len(seen), 'places in sight, x', min(xs), 'to', max(xs), '|', len(side), 'arrows at the sides, x', sorted(set(side)))
    check(f'in sight up to 16 dots from the edges {lo} and {hi}', min(xs) < lo + 40 and max(xs) > hi - 40 and min(xs) >= lo + 16 and max(xs) <= hi - 16)
    check('the arrow stands 16 dots inside the edge', side and set(side) == {lo + 16, hi - 16})
    print('seen near the right edge (x, y, tile, camera):', far[:12])
    print('all as expected' if not bad else f'{bad} WRONG')
except Exception as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 600))
P.finish(g)
