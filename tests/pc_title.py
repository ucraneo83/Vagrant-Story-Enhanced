"""The title screen's two lines (documentation/49) in the remastered and the original look, as pictures; a short press of Select leaves the game running, holding it exits. usage (Windows, graphics): pc_title.py [NAME]   pictures game/PC-tests/title_NAME_LOOK.png"""
import sys, os, time, pathlib, struct, zlib, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pc_game as P
name = sys.argv[1] if len(sys.argv) > 1 else 'x'; R = pathlib.Path(__file__).resolve().parents[1]; bad = []
for look in ('remastered', 'original'):
    O = P.OUTDIR / f'ti_{look}'; (O / 'pd/enhanced.look').mkdir(parents=True, exist_ok=True); (O / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': look, 'quality': 'handheld'})); (O / 's.cfg').write_text((R / 'pc/defaults/handheld.cfg').read_text())
    g = P.start(f'title_{look}', port=47797, wait=120, window='1280x800', env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None, 'SDL_VIDEO_DRIVER': 'offscreen'}); g.sock.settimeout(60); p = g.processes[0]
    try:
        g.wait_title(timeout=120); g.pause(False)
        if look == 'original': g.lua('rood.settings.set("plugin:enhanced.look/look", "original")', plugin='enhanced.look')
        time.sleep(6); f = (P.OUTDIR / f'title_{name}_{look}.ppm').resolve(); g.call('present_dump', path=str(f)); P.rood_rpc.wait_for_file(f, 20)
        g.call('input', buttons=['select'], vsyncs=20); time.sleep(2.5); short = p.poll() is None; g.call('input', buttons=['select'], vsyncs=600); t = time.time()
        while p.poll() is None and time.time() - t < 6: time.sleep(.05)
        ok = short and p.poll() is not None and .8 < time.time() - t < 3; print(look, 'short press: goes on' if short else 'short press: WRONG', f'held: ended {p.poll()} after {time.time() - t:.1f}s', 'ok' if ok else 'WRONG', flush=True); ok or bad.append(look)
    except Exception as x: print('STOPPED', look, type(x).__name__, x); bad.append(look)
    if p.poll() is None: P.finish(g)
print('WRONG' if bad else 'all as expected', bad); sys.exit(bool(bad))
