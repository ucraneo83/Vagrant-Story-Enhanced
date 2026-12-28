"""PC version, no graphics: the right stick turns and tilts the view as in the PlayStation patch 0.14. usage: pc_camera.py CARD PORT"""
import sys, struct, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
g = P.start(f'camera{sys.argv[2]}', card=sys.argv[1], port=int(sys.argv[2]), fast=True, env={'ROOD_RENDERER': 'null'}); g.sock.settimeout(60); bad = 0
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; C = NM['vs_battle_cameraCurrentSpherical']
def view(): return struct.unpack('<3i', bytes(g.read(C, 12)))
def push(x, y, n): g.call('input', right_stick=[x, y], vsyncs=n); g.run(n); g.run(30)
def say(n, ok, *m):
    global bad; bad += not ok; print(n, 'ok' if ok else 'WRONG', *m)
turn = lambda a, b: (b - a + 2048) % 4096 - 2048
try:
    g.wait_title(timeout=100); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); a = view(); print('yaw, pitch, distance', a); k = 1 if -0x300 <= a[1] <= -0x80 else None; print('pitch at 1')
    push(1, 0, 60); b = view(); say('right: the view turns right', 1200 < turn(a[0], b[0]) < 1420 and b[1:] == a[1:], turn(a[0], b[0]), 'units a second; 0.14 has 1350')
    push(-1, 0, 60); c = view(); say('left: back again', abs(turn(a[0], c[0])) < 40, c)
    push(0, -1, 30); d = view(); say('up: looks up', d[1] > c[1] and d[0] == c[0], c[1], '->', d[1]); push(0, -1, 240); d = view(); say('no flatter than the game itself', d[1] == -0x80, d[1])
    push(0, 1, 400); e = view(); say('down: looks down, no steeper than the game', e[1] == -0x300, e[1]); say('the distance stays', e[2] == a[2], e[2])
    push(.15, .15, 60); f = view(); say('a light touch does nothing', f == e, f); push(.5, 0, 60); h = view(); say('half way is slow', 60 < turn(f[0], h[0]) < 500, turn(f[0], h[0]))
    g.press('r1', vsyncs=4, settle=90); i = view(); say('R1 from in between: to the next 45 degrees', i[0] % 512 == 0, h[0], '->', i[0])
    g.write(NM['pc_enh_camera_tilt'], struct.pack('<i', 0)); push(0, 1, 40); j = view(); say('switched off: the stick zooms, no tilt', j[1] == i[1], j)
    print('all as expected' if not bad else f'{bad} WRONG')
except Exception as x: import traceback; traceback.print_exc(); bad += 1
P.finish(g); sys.exit(bad > 0)
