"""A room's own first scene with a fresh game's story flags (the test save, every flag 0) (story.json, and so pc_scenes.py, leaves many of them out): straight into the room, dialogue answered, a picture every STEP vsyncs.
usage: pc_roomfilm.py PORT TAG LOOK ZONE/ROOM VSYNCS STEP [FLAG:VALUE ...] [KEY=VALUE]   (WINDOW=640x400; CELL=x,surface,z,facing for a room without a door; FROM=vsync of the first picture) -> game/PC-tests/rf_TAG/V.ppm   (the same on the PlayStation: scene_warp.lua VS_DEST=ZONE:ROOM VS_STORY)"""
import sys, pathlib, json, shutil, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port, tag, look = int(sys.argv[1]), sys.argv[2], sys.argv[3]; z, r = map(int, sys.argv[4].split('/')); total, step = int(sys.argv[5]), int(sys.argv[6]); A = dict(a.split('=') for a in sys.argv[7:] if '=' in a); flags = [tuple(map(int, a.split(':'))) for a in sys.argv[7:] if '=' not in a]; win = A.pop('WINDOW', '640x400'); cell = A.pop('CELL', None); first = int(A.pop('FROM', 0)); hook = A.pop('HOOK', None); T = time.time(); R = pathlib.Path(__file__).resolve().parents[1]; q = 'handheld' if look == 'original' else look
O = P.OUTDIR / f'rf_{tag}'; shutil.rmtree(O, ignore_errors=True); (O / 'pd/enhanced.look').mkdir(parents=True); (O / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': 'original' if look == 'original' else 'remastered', 'quality': q})); (O / 's.cfg').write_text((R / f'pc/defaults/{q}.cfg').read_text() + ''.join(f'{k} {v}\n' for k, v in A.items()))
g = P.start(f'rf{port}', card='game/PC-card-copy.mcd', port=port, fast=True, wait=120, window=win, env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None}); g.sock.settimeout(100)
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; last = None
try:
    g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); g.write(NM['vs_main_stateFlags'] + 2, bytes(1022))
    for i, v in flags: g.write(NM['vs_main_stateFlags'] + i, bytes([v]))
    print(str(g.call('room_goto', zone=z, room=r, enemies=True, scripts=True, **({'cell': list(map(int, cell.split(',')))} if cell else {})))[:300])
    for k in range(200):
        g.run(2); s = g.state()
        if (s.get('zone'), s.get('room')) == (z, r): break
    print(f'{time.time() - T:.0f}s in', s.get('zone'), s.get('room'), flush=True)
    for v in range(0, first, 24): g.call('input', buttons=['circle'], vsyncs=2); g.run(24)
    for v in range(first, total, step):
        p = O / f'{v:05}.ppm'; g.call('present_dump', path=str(p.resolve())); g.call('input', buttons=['circle'], vsyncs=2) if v % 24 < step else None; g.run(step); P.rood_rpc.wait_for_file(p, 20)
        if hook: exec(open(hook).read())
        e = g.call('cutscene').get('event') or {}; now = (g.state().get('zone'), g.state().get('room'), e.get('id'), e.get('running'))
        if now != last: last = now; print(v, now, flush=True)
except BaseException as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 500))
finally: P.finish(g)
