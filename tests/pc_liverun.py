"""Scenes one after another at normal speed in one session, as a player meets them: a picture every EVERY seconds.
usage: pc_liverun.py PORT LOOK EVERY SCENE:SECONDS ...   -> game/PC-tests/liverun_PORT/SCENE_FRAME.ppm"""
import sys, pathlib, shutil, time, json; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port, look, every = int(sys.argv[1]), sys.argv[2], float(sys.argv[3]); R = pathlib.Path(__file__).resolve().parents[1]; O = P.OUTDIR / f'liverun_{port}'; shutil.rmtree(O, ignore_errors=True); (O / 'pd/enhanced.look').mkdir(parents=True); q = 'handheld' if look == 'original' else look; cfg = O / 'settings.cfg'
cfg.write_text((R / f'pc/defaults/{q}.cfg').read_text() + 'cutscene_auto_advance 1\ncutscene_dialogue_hold 14\n'); (O / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': 'remastered', 'quality': q}))
g = P.start(f'liverun{port}', port=port, fast=False, window='1280x800', env={'ROOD_SETTINGS': str(cfg), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None}); g.sock.settimeout(120); cs = lambda **k: g.call('cutscene', **k)
try:
    g.wait_title(timeout=170)
    if look == 'original': g.lua('rood.settings.set("plugin:enhanced.look/look", "original")', plugin='enhanced.look')
    for a in sys.argv[4:]:
        sc, _, sec = a.partition(':'); cs(action='start', scene=sc)
        while cs().get('busy'): time.sleep(.02)
        t = time.time(); k = 0; cs(action='play')
        while time.time() - t < float(sec):
            time.sleep(max(0, t + (k + 1) * every - time.time())); k += 1; f = cs().get('frame'); p = O / f'{sc[5:]}_{f:05}.ppm'; g.call('present_dump', path=str(p.resolve())); P.rood_rpc.wait_for_file(p, 20)
        print(sc, 'played to', f, flush=True)
except BaseException as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 500))
finally: P.finish(g)
