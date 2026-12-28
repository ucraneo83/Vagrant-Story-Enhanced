"""Plays story scenes in the port's scene player and takes a picture every STEP frames, as the window shows them.
usage: pc_scenes.py PORT LOOK(handheld|balanced|original) STEP SCENE[:FROM-TO] ...   (pictures: game/PC-tests/scenes_LOOK/SCENE/f00000.ppm)"""
import os, sys, pathlib, shutil, time, json; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port, look, step = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]); R = pathlib.Path(__file__).resolve().parents[1]; O = P.OUTDIR / f"scenes_{look}{os.environ.get('SC_TAG', '')}"; O.mkdir(parents=True, exist_ok=True); T = time.time()
cfg = O / 'settings.cfg'; q = 'handheld' if look == 'original' else look; cfg.write_text((R / f'pc/defaults/{q}.cfg').read_text() + 'cutscene_auto_advance 1\ncutscene_dialogue_hold 14\ncutscene_mark_interval 600\n' + os.environ.get('SC_CFG', '').replace(';', '\n').replace('=', ' ') + '\n')
data = O / 'plugin_data/enhanced.look'; data.mkdir(parents=True, exist_ok=True); (data / 'settings.json').write_text(json.dumps({'look': 'remastered', 'quality': q}))
g = P.start(f'scenes{port}', port=port, fast=True, window=os.environ.get('SC_WINDOW', '640x480' if look == 'original' else '1280x800'), env={'ROOD_SETTINGS': str(cfg), 'ROOD_PLUGIN_DATA': str(O / 'plugin_data'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None}); g.sock.settimeout(120)
cs = lambda **k: g.call('cutscene', **k)
def settle(guard=400):
    t = time.time()
    while time.time() - t < guard:
        s = cs()
        if not s.get('busy'): return s
        time.sleep(.01)
    raise SystemExit(f'busy too long: {s}')
try:
    g.wait_title(timeout=170)
    if look == 'original': g.lua('rood.settings.set("plugin:enhanced.look/look", "original")', plugin='enhanced.look'); time.sleep(1)
    for a in sys.argv[4:]:
        sc, _, r = a.partition(':'); lo, hi = map(int, r.split('-')) if r else (0, 2400); d = O / sc; shutil.rmtree(d, ignore_errors=True); d.mkdir()
        cs(action='start', scene=sc); s = settle(); cs(action='pause'); s = settle(); f = s['frame']; print(f'{time.time() - T:.0f}s', sc, 'starts', f, s.get('message'), flush=True)
        ids = {}; quiet = 0; to_end = os.environ.get('SC_END')  # (SC_END=1: on to the scene's real end, whatever follows it: until no script has run for 100 frames, or its number of frames)
        while f <= (max(int(to_end), 2) if to_end and int(to_end) > 1 else 20000 if to_end else hi) and not (to_end and f - quiet > 100 and quiet):
            want = max(lo, f + step)
            if want - f > 1: cs(action='seek', frame=want - 1); settle()
            p = d / f'f{want:05}.ppm'; g.call('present_dump', path=str(p.resolve())); cs(action='step', frames=1); s = settle()
            if s['frame'] == f: print('stands still at', f, s.get('message')); break
            f = s['frame']; ev = s.get('event') or {}; quiet = 0 if ev.get('running') else quiet or f
            if ev.get('running') and ev.get('id') not in ids: ids[ev['id']] = f
            if not P.rood_rpc.wait_for_file(p, 60): print('no picture', want)
            if os.environ.get('SC_HOOK'): exec(open(os.environ['SC_HOOK']).read())  # (a trap: what to do or measure after each picture)
        print(f'{time.time() - T:.0f}s', sc, 'done at', f, 'events', ids, flush=True)
except BaseException as x: print('STOPPED', type(x).__name__, x); print(P.log_tail(g, 900))
finally: P.finish(g)
