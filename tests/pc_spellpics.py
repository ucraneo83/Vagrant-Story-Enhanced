"""Spells and attacks with rings, grids and surfaces, started one after another by a foe in one room, in pictures: run it with two builds and compare (documentation/46). usage (Windows, graphics):
  [VSE_EXE=... VSE_NM=...] pc_spellpics.py NAME ZONE/ROOM ID,ID,... [STEP [LENGTH [ACTOR]]]   pictures game/PC-tests/spells_NAME/ID_NNNN.ppm"""
import sys, os, struct, time, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('LOOK', 'handheld'); os.environ['PICS'] = '0'; import play_lib as L
name, room = sys.argv[1:3]; ids = list(map(int, sys.argv[3].split(','))); step, length, who = [int(x) for x in sys.argv[4:7]] + [20, 360, 2][len(sys.argv[4:7]):]; T = time.time()
out = L.P.OUTDIR / f'spells_{name}'; out.mkdir(exist_ok=True); s = L.Play(f'sp_{name}', port=47700 + sum(map(ord, name)) % 60, card=str(L.P.OUTDIR.parent / 'PC-card-copy.mcd')); g = s.g; z, r = map(int, room.split('/'))
def heal():
    for i in range(16):
        q = s.u(L.NM['vs_battle_actors'] + 8 * i, 8); a = q and s.u(q + 64, 8)
        if a and s.i(a + 24, 2) > 0: g.write(a + 24, struct.pack('<4h', 999, 999, 200, 200)); g.write(a + 32, struct.pack('<h', 0))
try:
    g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); g.write(L.NM['vs_main_stateFlags'] + 2, (L.HERE / 'flags75.bin').read_bytes()[2:1024]); g.call('room_goto', zone=z, room=r, enemies=True, scripts=True)
    for _ in range(300):
        g.run(4)
        if s.where() == room: break
    g.run(200); print('in', s.where(), g.state()['actors'], flush=True)
    for i in ids:
        heal(); a = {}
        for _ in range(40):
            a = g.call('action', id=i, actor=who)
            if a.get('accepted') and not a.get('error'): break
            g.run(20)
        n0 = a.get('started', 0); n = most = 0
        while n < length and time.time() - T < 105:
            f = (out / f'{i:03}_{n:04}.ppm').resolve(); g.call('present_dump', path=str(f)); g.run(step); n += step; most = max(most, g.call('prims').get('cells', 0)); L.P.rood_rpc.wait_for_file(f, 20)
            if n % 100 < step: heal()
        print(i, 'accepted', a.get('accepted'), a.get('why'), 'most cells', most, f'{time.time() - T:.0f}s', flush=True)
        for _ in range(20):
            if not g.call('prims').get('cells', 0): break
            g.run(20)
except BaseException as x: import traceback; traceback.print_exc()
L.P.finish(g)
