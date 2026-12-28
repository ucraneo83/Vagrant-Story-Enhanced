"""Every change of scene from New Game on, dialogue answered, filmed picture by picture around the change (credits and title cards must stay, nothing may flash up). Three steps, so that the slow way there runs without graphics:
usage: pc_changes.py PORT find|save|film TAG [SECONDS]     then tests/pc_oddpics.py of_TAG (WSL) looks for pictures that do not fit their neighbours.   VSE_EXE chooses the program (a snapshot works with the program that made it only)"""
import sys, pathlib, json, shutil, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port, what, tag = int(sys.argv[1]), sys.argv[2], sys.argv[3]; secs = float(sys.argv[4]) if len(sys.argv) > 4 else 100; T = time.time(); R = pathlib.Path(__file__).resolve().parents[1]; O = P.OUTDIR / f'of_{tag}'; K = P.OUTDIR / f'keep/ch_{tag}'; K.mkdir(parents=True, exist_ok=True); LEAD, AFTER = 24, 40
def begin(snap=None):
    if what == 'film': shutil.rmtree(O / 'pd', ignore_errors=True)
    (O / 'pd/enhanced.look').mkdir(parents=True, exist_ok=True); (O / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': 'remastered', 'quality': 'handheld'})); (O / 's.cfg').write_text((R / 'pc/defaults/handheld.cfg').read_text())
    e = {'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None} | ({'ROOD_SNAPSHOT': str(snap.resolve())} if snap else {}) | ({} if what == 'film' else {'ROOD_RENDERER': 'null'})
    g = P.start(f'ch{port}', port=port, fast=True, wait=120, window='640x400', env=e); g.sock.settimeout(100); return g
def tick(g, v):   # the same presses at the same vsyncs in every run
    if v % 24 == 0: g.call('input', buttons=['circle'], vsyncs=3)
if what == 'film':
    shutil.rmtree(O, ignore_errors=True)
    for s in sorted(K.glob('*.snap')):
        if time.time() - T > secs: print('time over before', s.stem); break
        g = begin(s)
        try:
            v = v0 = g.status()['vsync']; g.pause(); a = s.stem.split('_')[0]; g.call('present_dump', path=str((O / a).resolve()), count=4 * (LEAD + AFTER))
            while v < v0 + LEAD + AFTER: tick(g, v); g.run(1); v += 1
            g.call('present_dump', path=str((O / 'rest').resolve()), count=0); print(s.stem, len(list(O.glob(f'{a}.*.ppm'))), f'{time.time() - T:.0f}s', flush=True)
        except BaseException as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 400))
        finally: P.finish(g)
    raise SystemExit
g = begin(); plan = json.loads((K / 'plan.json').read_text()) if what == 'save' else []; was = None; found = []
try:
    g.wait_title(timeout=100); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(3): g.press('circle', vsyncs=3, settle=60)
    v = g.status()['vsync']; v += (-v) % 4; g.run(v - g.status()['vsync']) if v > g.status()['vsync'] else None
    while time.time() - T < secs and (what == 'find' or plan):
        if plan and v == plan[0][0]: g.call('snapshot', action='save', path=str((K / f'{v}_{plan[0][1]}_{plan[0][2]}.snap').resolve())); print('saved', plan.pop(0), flush=True)
        tick(g, v); g.run(4); v += 4
        if what == 'find':
            s = g.state(); now = (s.get('zone'), s.get('room'))
            if now != was and was: found.append([v - LEAD, f'{was[0]}-{was[1]}', f'{now[0]}-{now[1]}']); print(v, was, '->', now, f'{time.time() - T:.0f}s', flush=True)
            was = now
    if what == 'find': (K / 'plan.json').write_text(json.dumps(found))
except BaseException as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 400))
finally: P.finish(g)
