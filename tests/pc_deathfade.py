"""The colours of a dying foe, picture by picture: the game's own fade (blue, black, gone) started on a standing foe of 24/9; the PlayStation shows no white in between (documentation/47). usage (Windows, graphics): [VSE_EXE=... VSE_NM=...] pc_deathfade.py NAME [SLOT]   exit 1 when a picture flashes; pictures game/PC-tests/fade_NAME"""
import sys, os, struct, time, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('LOOK', 'handheld'); os.environ['PICS'] = '0'; import play_lib as L
name = sys.argv[1]; slot = int(sys.argv[2]) if len(sys.argv) > 2 else 3; out = L.P.OUTDIR / f'fade_{name}'; shutil.rmtree(out, ignore_errors=True); out.mkdir(); s = L.Play(f'fd_{name}', port=47790, card=str(L.P.OUTDIR.parent / 'PC-card-copy.mcd')); g = s.g; bright = []
def light(f):
    b = f.read_bytes(); h = b.split(b'\n', 3); d = h[3]; w, n = map(int, h[1].split()); return sum(1 for i in range(0, len(d) - 2, 21) if min(d[i], d[i + 1], d[i + 2]) > 170)
def flashes(b): return [n for n in range(1, len(b) - 3) if b[n] > b[n - 1] + 25 and min(b[n + 1:n + 4]) < b[n] * .7 and min(b[n + 1:n + 4]) < b[n] - 25]
try:
    g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); g.write(L.NM['vs_main_stateFlags'] + 2, (L.HERE / 'flags75.bin').read_bytes()[2:1024]); g.call('room_goto', zone=24, room=9, enemies=True, scripts=True)
    for _ in range(300):
        g.run(4)
        if s.where() == '24/9': break
    g.run(240); R = [s.u(L.NM['vs_actors_actorRecords'] + 8 * i, 8) for i in range(17)]; a = R[slot]; st = lambda: s.u(a + 8) >> 8 & 15; print('in', s.where(), 'state', st(), hex(s.u(a + 8)))
    for _ in range(3):                                           # Ashley beside him, so that he stands in the middle of the picture
        f = next(q for q in g.state()['actors'] if q['slot'] == slot); s.place('x', f['x'] + 120); s.place('y', f['y'] - 2); s.place('z', f['z'] + 60); g.run(30)
    g.write(a + 8, struct.pack('<I', s.u(a + 8) & ~0xF00 | 0x200))
    for n in range(110):
        f = (out / f'{n:03}.ppm').resolve(); g.call('present_dump', path=str(f)); q = st(); g.run(1); L.P.rood_rpc.wait_for_file(f, 20); bright.append((light(f), q))
        if n > 20 and st() in (5, 0): break
    # one or two pictures brighter than the one before and those after; a foe that comes out of nowhere is white for longer
    print(bright); bad = flashes([b for b, _ in bright]); print('FLASH in pictures' if bad else 'no flash', bad)
except BaseException as x: import traceback; traceback.print_exc(); bad = [-1]
L.P.finish(g); sys.exit(bool(bad))
