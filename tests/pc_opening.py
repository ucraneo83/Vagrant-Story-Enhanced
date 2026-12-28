"""The title screen left alone: which rooms and story scripts the game plays by itself, without graphics. usage: pc_opening.py PORT [SECONDS] [STEP]"""
import sys, pathlib, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port = int(sys.argv[1]); secs = int(sys.argv[2]) if len(sys.argv) > 2 else 95; step = int(sys.argv[3]) if len(sys.argv) > 3 else 20; T = time.time()
g = P.start(f'open{port}', port=port, fast=True, movies='movies' in sys.argv, env={'ROOD_RENDERER': 'null'}); g.sock.settimeout(60); was = None
try:
    if 'movies' not in sys.argv: g.wait_title(timeout=100)
    g.pause(); v0 = g.status()['vsync']; print('from vsync', v0)
    while time.time() - T < secs:
        g.run(step); st = g.status(); s = g.state(); e = g.call('cutscene').get('event') or {}; now = (s.get('zone'), s.get('room'), e.get('id'), e.get('running'), s.get('intro_state'))
        if now != was: was = now; print(st['vsync'], now, flush=True)
    print('at the end', st['vsync'], {k: st[k] for k in list(st)[:14]})
except BaseException as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 600))
finally: P.finish(g)
