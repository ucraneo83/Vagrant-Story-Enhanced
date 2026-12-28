"""Starts one of a room's own events in our version, as tests/scene_warp.lua does on the PlayStation (VS_EVENT = 8192 + N), and films it.
usage: pc_roomevent.py PORT ZONE/ROOM N FRAMES STEP [CELL=x,0,z,0] [KEY=VALUE ...]   pictures: game/PC-tests/ev_ZONE_ROOM_N"""
import sys, pathlib, json, struct; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port = int(sys.argv[1]); z, r = map(int, sys.argv[2].split('/')); n, frames, step = map(int, sys.argv[3:6]); args = dict(a.split('=') for a in sys.argv[6:]); cell = args.pop('CELL', None); R = pathlib.Path(__file__).resolve().parents[1]
O = P.OUTDIR / f'ev_{z}_{r}_{n}'; (O / 'pd/enhanced.look').mkdir(parents=True, exist_ok=True); (O / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': 'remastered', 'quality': 'handheld'})); (O / 's.cfg').write_text((R / 'pc/defaults/handheld.cfg').read_text() + ''.join(f'{k} {v}\n' for k, v in args.items()))
g = P.start(f'evrun{port}', card='game/PC-card-copy.mcd', port=port, fast=True, wait=120, window='960x720', env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_GI': None}); g.sock.settimeout(60)
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; q = lambda a: struct.unpack('<Q', bytes(g.read(a, 8)))[0]
try:
    g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); g.call('room_goto', zone=z, room=r, enemies=True, scripts=True, **({'cell': list(map(int, cell.split(',')))} if cell else {})); g.run(420); print('room', g.state().get('zone'), g.state().get('room'))
    t = q(NM['_mpdClearedSection']); kept = bytes(g.read(t, 36)); g.write(t, struct.pack('<2B', 32, 0) + b'\xff' * 30 + struct.pack('<BHB', 0x20, 0x8000 + n, 255)); g.run(3); g.write(t, kept); print('event', n)
    for f in range(0, frames, step):
        p = O / f'{f:05}.ppm'; g.call('present_dump', path=str(p.resolve())); g.run(step); P.rood_rpc.wait_for_file(p, 20)
        if f % 24 < step: g.call('input', buttons=['circle'], vsyncs=2) if f < 240 else None
    print('actors', json.dumps(g.state().get('actors'))[:400])
except BaseException as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 400))
finally: P.finish(g)
