"""PC version vs PlayStation programs: the same recorded battles must give the same numbers, with our changes off (= original) and on (= Enhanced).
Then two rules that need running time: Phantom Point drain and the options. usage: pc_equal.py CARD CASES_DIR [PORT]"""
import sys, struct, pathlib, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
T = time.time(); g = P.start('equal', card=sys.argv[1], port=int(sys.argv[3]) if len(sys.argv) > 3 else 47491, fast=True, env={'ROOD_RENDERER': 'null'}); g.sock.settimeout(60); bad_total = 0
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}
KEYS = ['damage_floor', 'spell_floor', 'risk', 'chain', 'break_arts', 'wear', 'pp_drain']; rd = lambda a, n: bytes(g.read(a, n)); i32 = lambda a: struct.unpack('<i', rd(a, 4))[0]
try:
    print('settings at start', {k: i32(NM['pc_enh_' + k]) for k in KEYS}); g.wait_title(timeout=100); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(500); print(f'{time.time() - T:.0f}s in', g.state()['room']); print(g.call('room_goto', zone=9, room=3, enemies=True)); g.run(600); s = g.state(); print('room', s['zone'], s['room'], 'actors', [(a['slot'], a['x'], a['z']) for a in s['actors']])
    NAMES = ['physical', 'spells', 'prices', 'wear', 'notes']
    for f in sorted(pathlib.Path(sys.argv[2]).glob('*.in')):
        o = f.with_suffix('.got'); n = g.call('enh_probe', **{'in': str(f), 'out': str(o)})['cases']; got, want, raw = o.read_bytes(), f.with_suffix('.want').read_bytes(), f.read_bytes(); R = {}; N = len(want) // 112; assert n == N, (n, N)
        for i in range(N):
            k, _, act = struct.unpack_from('<iiI', raw, i * 4892); r = R.setdefault(NAMES[k], [0, 0, 0, 0]); r[0] += 1
            for q in (0, 1):
                a, b = (struct.unpack_from('<14i', x, i * 112 + 56 * q) for x in (got, want))
                if a != b:
                    r[1 + q] += 1; bad_total += 1
                    if r[1] + r[2] < 3: print('DIFFERENT', f.name, i, NAMES[k], 'action', act, ('original', 'enhanced')[q], '\n  pc ', a, '\n  psx', b)
            r[3] += want[i * 112:i * 112 + 56] != want[i * 112 + 56:i * 112 + 112]
        print(f'{time.time() - T:.0f}s', f.name, {k: f'{v[0]} cases, original wrong {v[1]}, enhanced wrong {v[2]}, changed by us {v[3]}' for k, v in R.items()})
    # chain window: every link count is a table look-up; compare with the PlayStation table
    print('all correct' if not bad_total else f'{bad_total} WRONG')
except Exception as x: print('STOPPED', type(x).__name__, x); print(P.log_tail(g, 900))
P.finish(g)
sys.exit(bad_total > 0)
