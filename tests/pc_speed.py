"""Real-time speed of the Windows version in the first room. usage: pc_speed.py CARD NAME PORT [KEY=VALUE ...] (environment, e.g. ROOD_SCALE=1)"""
import sys, time, pathlib, json; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
T = time.time(); say = lambda *a: print(f'{time.time() - T:5.1f}s', *a, flush=True)
g = P.start(sys.argv[2], card=sys.argv[1], port=int(sys.argv[3]), window='1280x960', env=dict({'ROOD_SCALE': '4'}, **dict(a.split('=', 1) for a in sys.argv[4:]))); g.sock.settimeout(40)
try:
    g.wait_title(timeout=100); say('title'); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); g.pause(False)
    for k in range(2):
        a, t = g.status(), time.time(); time.sleep(4); b, u = g.status(), time.time(); say('game steps/s %.1f (59.9 is full speed), pictures/s %.1f' % ((b['vsync'] - a['vsync']) / (u - t), (b['window_presents'] - a['window_presents']) / (u - t)))
    try: say('perf', json.dumps(g.call('perf'))[:1500])
    except Exception as x: say('perf', x)
except Exception as x: say('STOPPED', type(x).__name__, x)
P.finish(g)
