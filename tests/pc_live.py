"""Pictures of a scene while it plays at normal speed, the smoothed in-between ones too (pc_scenes.py takes the game's own frames, standing still).
usage: pc_live.py PORT LOOK SCENE FROM COUNT [WINDOW] [CFG;CFG]   -> game/PC-tests/live_LOOK/NNN.ppm"""
import sys, pathlib, shutil, time, json; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port, look, sc, fr, n = int(sys.argv[1]), sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); win = sys.argv[6] if len(sys.argv) > 6 else '1280x800'; R = pathlib.Path(__file__).resolve().parents[1]
O = P.OUTDIR / f'live_{look}'; shutil.rmtree(O, ignore_errors=True); O.mkdir(parents=True); cfg = O / 'settings.cfg'; q = 'handheld' if look == 'original' else look
cfg.write_text((R / f'pc/defaults/{q}.cfg').read_text() + 'cutscene_auto_advance 1\ncutscene_dialogue_hold 14\n' + (sys.argv[7].replace(';', '\n').replace('=', ' ') + '\n' if len(sys.argv) > 7 else '')); (O / 'pd/enhanced.look').mkdir(parents=True); (O / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': 'remastered', 'quality': q}))
g = P.start(f'live{port}', port=port, fast=False, window=win, env={'ROOD_SETTINGS': str(cfg), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None}); g.sock.settimeout(120); cs = lambda **k: g.call('cutscene', **k)
def settle():
    while cs().get('busy'): time.sleep(.02)
try:
    g.wait_title(timeout=170)
    if look == 'original': g.lua('rood.settings.set("plugin:enhanced.look/look", "original")', plugin='enhanced.look')
    cs(action='start', scene=sc); settle(); cs(action='pause'); settle(); cs(action='seek', frame=fr); settle(); a = g.status().get('presents'); cs(action='play'); time.sleep(.3); F = []
    for i in range(n):
        p = O / f'{i:03}.ppm'; g.call('present_dump', path=str(p.resolve())); P.rood_rpc.wait_for_file(p, 20); F.append(cs()['frame'])
    print('frames', F[0], '-', F[-1], 'presents', g.status().get('presents') - (a or 0), json.dumps(g.call('graphics'))[:0])
except BaseException as x: print('STOPPED', type(x).__name__, x)
finally: P.finish(g)
