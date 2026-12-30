"""The last boss's special attack "Bloody Sin" as he does it himself (documentation/46), as tests/scene_lastboss.lua does on the PlayStation. usage (Windows, graphics):
  pc_lastboss.py find SECONDS               a new game set into room 27/1 with the story's flags; everybody is healed, the boss kept at 250 HP; a state every 600 vsyncs, kept from before the attack: game/PC-tests/keep/sin/before.snap
  pc_lastboss.py film NAME STEP FROM TO     from that state, a picture every STEP vsyncs: game/PC-tests/film_sin_NAME"""
import sys, os, json, struct, time, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('LOOK', 'handheld'); os.environ['PICS'] = '0'; import play_lib as L
FLAGS = '130=82 171=3 174=1 180=3 186=1 187=25 190=6 193=1 194=1 195=1 196=1 210=40 229=10 232=1 246=1 278=1 290=10 343=1 346=1 349=1 355=1 359=1 366=1 375=1 925=2'   # (as game/PC-tests/art/boss.sh)
K = L.P.OUTDIR / 'keep/sin'; T = time.time(); film = sys.argv[1] == 'film'
s = L.Play('lastboss', port=47796, snapshot=str(K / 'before.snap') if film else None, card=str(L.P.OUTDIR.parent / 'PC-card-copy.mcd')); g = s.g
def heal():
    for i in range(16):
        r = s.u(L.NM['vs_battle_actors'] + 8 * i, 8); a = r and s.u(r + 64, 8)
        if a and s.i(a + 24, 2) > 0: g.write(a + 24, struct.pack('<4h', 250 if i else 999, 999, 200, 200))
def cells():
    j = g.call('prims'); return j.get('cells', 0), j.get('native', 0), j.get('patches', 0)
try:
    if film:
        out = L.P.OUTDIR / f'film_sin_{sys.argv[2]}'; shutil.rmtree(out, ignore_errors=True); out.mkdir(); step, a, b = map(int, sys.argv[3:6]); n = 0
        while n < b:
            g.run(step); n += step; heal() if n % 120 < step else None
            if n >= a: f = (out / f'{n:05}.ppm').resolve(); g.call('present_dump', path=str(f)); g.run(1); n += 1; L.P.rood_rpc.wait_for_file(f, 20)
        print('filmed to', n)
    else:
        g.press('start', vsyncs=4, settle=90)
        for _ in range(2): g.press('circle', vsyncs=3, settle=90)
        g.run(400); f = bytearray(1022)
        for a, b in (x.split('=') for x in FLAGS.split()): f[int(a) - 2] = int(b)
        g.write(L.NM['vs_main_stateFlags'] + 2, bytes(f)); print(g.call('room_goto', zone=27, room=1, enemies=True, scripts=True, cell=[15, 0, 17, 0]).get('message'))
        for _ in range(400):
            g.run(4)
            if s.where() == '27/1': break
        n = 0; two = [K / 'a.snap', K / 'b.snap']; many = 0; print('in', s.where(), g.state()['actors'][:4], flush=True)
        while time.time() - T < float(sys.argv[2]):
            if n % 600 == 0: g.call('snapshot', action='save', path=str(two[n // 600 % 2])); heal()
            g.run(30); n += 30; c = cells()
            if n % 300 == 0: heal(); print(n, 'cells', c, 'busy', s.busy(), g.state().get('hp'), f'{time.time() - T:.0f}s', flush=True)
            many = many + 1 if c[0] >= 128 else 0
            if many >= 4: shutil.copy(two[(n // 600 + 1) % 2], K / 'before.snap'); print('FOUND at', n, c, 'the state is from', (n // 600 - 1) * 600); break
except BaseException as x: import traceback; traceback.print_exc()
L.P.finish(g)
