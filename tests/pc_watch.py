"""A variable of the game through a story scene, without graphics: each change with its frame and the script's place (the same on the PlayStation: scene_warp.lua VS_WATCH).
usage: pc_watch.py PORT SCENE LAST_FRAME NAME:BYTES[:i8] ...   (names as in nm.txt)"""
import sys, pathlib, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port, sc, last = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]); O = P.OUTDIR / f'watch{port}'; O.mkdir(exist_ok=True); cfg = O / 'settings.cfg'; cfg.write_text('cutscene_auto_advance 1\ncutscene_dialogue_hold 14\n')
sym = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}
g = P.start(f'w{port}', port=port, fast=True, env={'ROOD_SETTINGS': str(cfg), 'ROOD_RENDERER': 'null'}); g.sock.settimeout(120); cs = lambda **k: g.call('cutscene', **k)
def wait():
    while cs().get('busy'): time.sleep(.001)
W = [(a.split(':')[0], int(a.split(':')[1]), a.endswith(':i8')) for a in sys.argv[4:]]; was = {}
try:
    g.wait_title(timeout=170); cs(action='start', scene=sc); wait(); cs(action='pause'); wait()
    while True:
        s = cs(); f = s['frame']
        for n, b, sg in W:
            v = bytes(g.read(sym[n], b)); t = ' '.join(str(x - 256 if sg and x > 127 else x) for x in v)
            if was.get(n) != t: was[n] = t; e = s.get('event') or {}; print(f, n, t, 'event', e.get('id'), [(x['offset'], x['name'][9:]) for x in e.get('threads', [])], flush=True)
        if f >= last: break
        cs(action='step', frames=1); wait()
except BaseException as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 500))
finally: P.finish(g)
