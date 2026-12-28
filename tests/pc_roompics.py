"""Every room of the game in pictures: the view on entering and after two quarter turns of the camera, without enemies and scripts, the same moments in either look.
usage: pc_roompics.py CARD PORT PART OF LOOK(handheld|balanced|original) [ZONE-ROOM,...]   (pictures: game/PC-tests/rooms_LOOK/ZZ-RR_N.ppm)"""
import os, sys, pathlib, time, json; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
card, port, part, of, look = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; T = time.time(); R = pathlib.Path(__file__).resolve().parents[1]
QUALITY = 'handheld' if look == 'original' else look
ONLY = [tuple(map(int, x.split('-'))) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
O = P.OUTDIR / f"rooms_{look}{os.environ.get('RP_TAG', '')}"; O.mkdir(exist_ok=True); D = O / f'pd{port}/enhanced.look'; D.mkdir(parents=True, exist_ok=True); (D / 'settings.json').write_text(json.dumps({'look': 'remastered', 'quality': QUALITY}))
cfg = O / f'settings{port}.cfg'; cfg.write_text((R / f'pc/defaults/{QUALITY}.cfg').read_text())
def begin():
    g = P.start(f'rp{port}', card=card, port=port, fast=True, window='640x480' if look == 'original' else '1280x720' if look == 'balanced' else '1280x800', env={'ROOD_SETTINGS': str(cfg), 'ROOD_PLUGIN_DATA': str(O / f'pd{port}'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None})
    g.sock.settimeout(90); g.wait_title(timeout=170)
    if look == 'original': g.lua('rood.settings.set("plugin:enhanced.look/look", "original")', plugin='enhanced.look'); time.sleep(1)
    g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); return g
g = begin(); r = g.call('rooms'); L = r if isinstance(r, list) else r.get('rooms') or r.get('list') or []; mine = ONLY or [(x['zone'], x['room']) for x in L][part::of]; done = 0; skipped = []
def enter(z, m):
    g.call('room_goto', zone=z, room=m, enemies=False, scripts=False)
    for _ in range(90):
        g.run(20); s = g.call('room_goto', action='status'); st = g.state()
        if s.get('phase') in (0, 4) and (st['zone'], st['room']) == (z, m): return True
        if s.get('phase') == 0 and 'Arrived' not in (s.get('message') or ''): return s.get('message') or 'no message'
    return s.get('message')
for z, m in mine:
    for attempt in (0, 1):
        try:
            r = enter(z, m)
            if r is not True:
                if attempt or 'waiting' not in (r or ''): skipped.append((z, m)); break
                P.finish(g); g = begin(); continue
            g.run(80)
            for k in range(3):
                p = O / f'{z:02}-{m:02}_{k}.ppm'; g.call('present_dump', path=str(p.resolve())); g.run(4)
                if not P.rood_rpc.wait_for_file(p, 60): print('no picture', z, m, k)
                if k < 2: g.hold('l1', 24); g.run(50)
            done += 1; break
        except Exception as x:
            print('STOPPED in', z, m, type(x).__name__, str(x)[:120], flush=True)
            for p in g.processes: p.kill()
            g = begin(); break
print(f'{time.time() - T:.0f}s rooms {done}, not entered {len(skipped)}', skipped, flush=True); P.finish(g)
