"""One attack of a foe filmed from a save state of the fight, started by its name with the program's `action` command. usage (Windows, graphics): [VSE_EXE=... VSE_NM=...] pc_action.py STATE NAME STEP FROM [ACTION [ACTOR]]   pictures game/PC-tests/film_sin_NAME"""
import sys, os, struct, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('LOOK', 'handheld'); os.environ['PICS'] = '0'; import play_lib as L
out = L.P.OUTDIR / ('film_sin_' + sys.argv[2]); out.mkdir(exist_ok=True); s = L.Play('sin', port=47795, snapshot=sys.argv[1]); g = s.g; T = time.time()
try:
    A = L.NM['vs_main_actions']; B = bytes(g.read(A, 256 * 52)); word = sys.argv[5] if len(sys.argv) > 5 else 'Bloody'; who = int(sys.argv[6]) if len(sys.argv) > 6 else 2; want = bytes(10 + ord(c) - 65 if c.isupper() else 36 + ord(c) - 97 for c in word); ids = [i for i in range(256) if want in B[52 * i:52 * i + 52]]; print('actions', ids, 'where', s.where(), s.st()['actors'][:3], flush=True)
    for q in filter(None, os.environ.get('POKE', '').split(',')): g.write(L.NM[q.split('=')[0]], struct.pack('<i', int(q.split('=')[1])))   # (POKE=name=value,...: a setting of the program for the test)
    g.run(120); r = None
    for _ in range(60):
        r = g.call('action', id=ids[0], actor=who)
        if r.get('accepted', True) and not r.get('error'): break
        g.run(20)
    print(r, flush=True); n = 0
    while time.time() - T < 95 and n < 1500:
        g.run(int(sys.argv[3])); n += int(sys.argv[3])
        if n < int(sys.argv[4]): continue
        f = (out / f'{n:05}.ppm').resolve(); g.call('present_dump', path=str(f)); g.run(1); n += 1; L.P.rood_rpc.wait_for_file(f, 20)
    print('steps', n)
except Exception as x: print('STOPPED', type(x).__name__, x)
L.P.finish(g)
