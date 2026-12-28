"""Are the pictures kept for the smooth motion whole when only their changed tiles are copied (enh_small_copy)? The game reads both back after every 11th copy and compares all six images. Also the time: the section "keep picture" with and without.
usage: pc_copycheck.py PORT SCENE[:SECONDS] ...   (CHECK=-11: drawing is not noted, the check must find faults)"""
import os, sys, pathlib, time, re, json; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port = int(sys.argv[1]); R = pathlib.Path(__file__).resolve().parents[1]; O = P.OUTDIR / f'cc{port}'; D = O / 'pd/enhanced.look'; D.mkdir(parents=True, exist_ok=True); (D / 'settings.json').write_text(json.dumps({'look': 'remastered', 'quality': 'handheld'})); cfg = O / 's.cfg'; cfg.write_text((R / 'pc/defaults/handheld.cfg').read_text() + 'cutscene_auto_advance 1\ncutscene_dialogue_hold 14\n')
g = P.start(f'copycheck{port}', port=port, wait=120, window='640x400', env={'ROOD_SETTINGS': str(cfg), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_COPY_CHECK': os.environ.get('CHECK', '11'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None}); g.sock.settimeout(200); cs = lambda **k: g.call('cutscene', **k); t = time.time()
try:
    g.wait_title(timeout=170); g.pause(False)
    for a in sys.argv[2:]:
        sc, _, secs = a.partition(':'); cs(action='start', scene=sc)
        while cs().get('busy'): time.sleep(.05)
        g.pause(False); time.sleep(float(secs or 20)); L = pathlib.Path(g.log).read_text(errors='replace'); print(f'{time.time() - t:4.0f}s {sc}: frame', cs().get('frame'), '|', ([l for l in L.splitlines() if 'copies compared' in l] or ['none yet'])[-1], '|', len(re.findall('WRONG', L)), 'wrong', *[l for l in L.splitlines() if 'WRONG' in l or 'cannot read' in l][:3], flush=True)
except BaseException as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 600))
finally: P.finish(g)
