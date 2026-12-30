"""The wide picture against the 4:3 one, with the camera moving (rule of 30 December 2026: edges and scrolling in every shape). The same game moments are drawn as 4:3, 16:10 and 16:9 in one window, so every dot has the same place:
where two shapes both show the scene they must be alike (nothing cut, missing or coloured otherwise towards the edge), the outer strips must not be empty where the wider shape is not, and the picture must turn in even steps.
usage (Windows, graphics): [VSE_EXE=... VSE_NM=...] pc_edges.py NAME [ZONE/ROOM ...]   exit 1 when something is wrong; pictures game/PC-tests/edges_NAME (sheet.sh)"""
import sys, os, struct, time, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('LOOK', 'handheld'); os.environ['PICS'] = '0'; import play_lib as L
name = sys.argv[1]; rooms = sys.argv[2:] or ['32/3', '48/13', '23/2']; W, H = 854, 480; SHAPES = ['4:3', '16:10', '16:9']; WIDE = {'4:3': 640, '16:10': 768, '16:9': 853}; N, STEP = 24, 2; T = time.time(); bad = []
out = L.P.OUTDIR / f'edges_{name}'; shutil.rmtree(out, ignore_errors=True); out.mkdir(); s = L.Play(f'ed_{name}', port=47798, window=f'{W}x{H}', card=str(L.P.OUTDIR.parent / 'PC-card-copy.mcd')); g = s.g
def pic(f):
    b = f.read_bytes(); h = b.split(b'\n', 3); w, n = map(int, h[1].split()); return w, n, h[3]
def cell_means(p, x0, x1, k=16):
    """Mean brightness of blocks of k x k dots between the columns x0 and x1, without the rows of gauges, words and map."""
    w, n, d = p; r = {}
    for y in range(int(n * .2), int(n * .66) - k, k):
        for x in range((x0 + k - 1) // k * k, x1 - k + 1, k): r[x, y] = sum(sum(d[3 * (w * yy + x):3 * (w * yy + x + k):7]) for yy in range(y, y + k, 5)) / (len(range(y, y + k, 5)) * len(range(0, 3 * k, 7)))
    return r
try:
    g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); g.write(L.NM['vs_main_stateFlags'] + 2, (L.HERE / 'flags75.bin').read_bytes()[2:1024])
    for room in rooms:
        z, r = map(int, room.split('/')); g.call('room_goto', zone=z, room=r, enemies=False, scripts=False)
        for _ in range(300):
            g.run(4)
            if s.where() == room: break
        g.run(200); g.call('snapshot', action='mark'); film = {}
        for a in SHAPES:
            g.call('snapshot', action='rewind'); g.call('graphics', view_aspect=a); g.run(8); film[a] = []; g.call('input', buttons=['l1'], vsyncs=N * STEP + 20)
            for k in range(N):
                f = (out / f"{z:02}-{r:02}_{a.replace(':', 'x')}_{k:02}.ppm").resolve(); g.call('present_dump', path=str(f)); g.run(STEP); L.P.rood_rpc.wait_for_file(f, 20); film[a].append(pic(f))
        w = film['4:3'][0][0]; mid = w // 2; scale = w / W; notes = []
        for a, b in (('4:3', '16:10'), ('16:10', '16:9')):                       # the narrower shape's whole picture inside the wider one
            half = int(WIDE[a] / 2 * scale) - 3; worst = (0,)
            for k in range(0, N, 3):
                p, q = (cell_means(film[x][k], mid - half, mid + half) for x in (a, b)); d = max((abs(p[c] - q[c]), c, k) for c in p); worst = max(worst, d); far = sum(abs(p[c] - q[c]) > 24 for c in p)
                if far > 3: bad.append((room, a, b, k, 'blocks unlike', far)); break
            notes.append(f'{a} in {b}: worst block {worst[0]:.0f} at {worst[1:]}')
        for a in ('16:10', '16:9'):                                              # its outer strips: as lively as the strips just inside
            half = int(WIDE[a] / 2 * scale) - 2; inner = int(WIDE['4:3'] / 2 * scale); empty = 0
            for k in range(0, N, 3):
                m = cell_means(film[a][k], mid - half, mid + half, 8); o = [v for (x, y), v in m.items() if abs(x + 4 - mid) > inner]; i = [v for (x, y), v in m.items() if inner - 40 < abs(x + 4 - mid) <= inner]; empty += sum(v < 3 for v in o) / len(o) > .5 and sum(v < 3 for v in i) / len(i) < .1
            notes.append(f'{a}: pictures with empty strips {empty}'); empty > 1 and bad.append((room, a, 'empty strips', empty))
        for a in SHAPES:                                                         # even steps: the change from one picture to the next has no jumps
            half = int(WIDE[a] / 2 * scale) - 2; m = [cell_means(x, mid - half, mid + half) for x in film[a]]; c = [sum(abs(p[i] - q[i]) for i in p) / len(p) for p, q in zip(m, m[1:])][4:]; typ = sorted(c)[len(c) // 2]
            notes.append(f'{a}: steps {typ:.1f} usual, {max(c):.1f} most'); typ > .5 and max(c) > 3.5 * typ and bad.append((room, a, 'a jump', round(max(c) / typ, 1)))
        print(room, f'{time.time() - T:.0f}s', '; '.join(notes), flush=True)
except BaseException as x: import traceback; traceback.print_exc(); bad.append('stopped')
L.P.finish(g); print('WRONG' if bad else 'all as expected', bad); sys.exit(bool(bad))
