"""Windows version: Continue from a copied PSX save, walk 9/0 -> 9/16 -> 9/3 through the real doors, fight the first Bat with real button presses."""
import sys, math, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
g = P.start('fight', card=sys.argv[1], fast=True, env={'ROOD_SCALE': '4'}); T = 128
def screen(n):
    try: g.present_screenshot(str(g.out / f'{n}.ppm'), timeout=30)
    except Exception as x: None if (g.out / f'{n}.capture.ppm').exists() else print('no picture', n, x)
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.OUTDIR / 'nm.txt') if len(l.split()) == 3}
def i32(name, off=0): b = g.read(NM[name] + off, 4); b = b if isinstance(b, (bytes, bytearray)) else bytes(b); return int.from_bytes(b, 'little', signed=True)
def val(p): return i32('vs_battle_cameraCurrentSpherical')
def where(): s = g.state(); return s['zone'], s['room'], s['player']
D = {0: ['down'], 0x800: ['up'], 0x400: ['left'], 0xC00: ['right'], 0x200: ['down', 'left'], 0xE00: ['down', 'right'], 0x600: ['up', 'left'], 0xA00: ['up', 'right']}
def steer(dx, dz, n=6):
    yaw = val('vs_battle_cameraCurrentSpherical.values.yaw'); yaw = yaw if isinstance(yaw, int) else 0
    def dot(d): th = (d + yaw + 0x800) * math.pi / 2048; return -math.sin(th) * dx - math.cos(th) * dz
    g.hold(D[max(D, key=dot)], n)
def walk(x, z, room, limit=260):
    last = None; still = 0
    for k in range(limit):
        zo, ro, p = where()
        if ro != room: return 'room'
        if not p: g.run(10); continue
        dx, dz = x * T + 64 - p['x'], z * T + 64 - p['z']
        if abs(dx) < 40 and abs(dz) < 40: return 'there'
        steer(dx, dz); still = still + 1 if last == (p['x'], p['z']) else 0; last = (p['x'], p['z'])
        if still > 6: side = 1 if k % 2 else -1; [steer(-dz * side, dx * side) for _ in range(8)]; still = 0
    return f'late at {where()}'
def settle():
    for _ in range(80):
        g.run(15)
        if where()[2]: break
    g.run(60)
try:
    g.wait_title(timeout=240); g.pause(); g.press('start', vsyncs=4, settle=90); screen('files'); g.press('circle', vsyncs=3, settle=90); g.press('circle', vsyncs=3, settle=90); settle(); g.run(200); print('in', where()); screen('start')
    for room, (x, z) in ((0, (3, 17)), (16, (3, 10))):
        for t in range(4):
            r = walk(x, z, room); print('room', room, 'to door', (x, z), r)
            if r != 'room': steer(0, 1, 40); g.run(60)
            if where()[1] != room: break
        settle(); print('now in', where()[:2]); screen(f'room{where()[1]}')
    a = g.state()['actors']; print('actors', a)
    def hp(s):
        for q in g.call('battle_state')['actors']:
            if q.get('actor', {}).get('id') == s: return q['actor'].get('currentHP')
    foes = [q['slot'] for q in a if q['slot']]; print('hp', [(s, hp(s)) for s in [0] + foes])
    g.press('circle', vsyncs=4, settle=60); start = {s: hp(s) for s in foes}; aimed = 0
    for t in range(60):
        s = g.state(); me = s['player']; alive = [q for q in s['actors'] if q['slot'] and isinstance(hp(q['slot']), int) and hp(q['slot']) > 0]
        if not alive or not me: break
        e = min(alive, key=lambda q: (q['x'] - me['x']) ** 2 + (q['z'] - me['z']) ** 2); d = math.hypot(e['x'] - me['x'], e['z'] - me['z'])
        if d > 170: steer(e['x'] - me['x'], e['z'] - me['z'], 10); continue
        g.press('circle', vsyncs=4, settle=40); aimed += 1
        if aimed <= 2: screen(f'aim{aimed}')
        g.press('circle', vsyncs=4, settle=60)
        if aimed <= 2: screen(f'hit{aimed}')
        g.run(60); print('try', t, 'distance', round(d), 'foes', {q: hp(q) for q in foes}, 'Ashley', hp(0))
        if any(isinstance(hp(q), int) and hp(q) <= 0 for q in foes): screen('won'); print('DEFEATED one'); break
    print('start', start, 'end', {q: hp(q) for q in foes}); screen('end')
except Exception as x: print('STOPPED:', type(x).__name__, x)
print('--- log:', [l for l in P.log_tail(g, 200000).splitlines() if any(w in l for w in ('UNIMPLEMENTED', 'crash', 'stack]', 'error'))][-6:]); g.close()
