"""Ordinary play filmed picture by picture, once with Reduced flashing off and once on: menu, changes of room, walking, Game Over. The option must leave them as they are.
usage: pc_flashplay.py film PORT CARD 0|1 [PART ...]    -> game/PC-tests/flashplay/0|1/PART/00000.ppm (Windows)
       pc_flashplay.py compare [on=FOLDER] [least=N]     (WSL, numpy) how many pictures of each part are held back; least=N: fails when no part is held N pictures (for a filter known to be faulty)"""
import sys, pathlib, json, shutil, time, struct; sys.path.insert(0, str(pathlib.Path(__file__).parent)); R = pathlib.Path(__file__).resolve().parents[1]; O = R / 'game/PC-tests/flashplay'
ROOMS = {'room_dark': (12, 0), 'room_city': (39, 0), 'room_forest': (40, 13), 'room_wall': (22, 4)}; PARTS = ['menu', *ROOMS, 'gameover']
def film():
    import pc_game as P
    on = sys.argv[4]; want = sys.argv[5:] or PARTS; D = O / on; (D / 'pd/enhanced.look').mkdir(parents=True, exist_ok=True); (D / 'pd/enhanced.look/settings.json').write_text('{"look": "remastered", "quality": "handheld"}'); T = time.time()
    (D / 's.cfg').write_text((R / 'pc/defaults/handheld.cfg').read_text() + f'enh_reduced_flash {on}\n'); NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}
    g = P.start(f'fp{on}', card=sys.argv[3], port=int(sys.argv[2]), fast=True, wait=150, window='320x200', env={'ROOD_SETTINGS': str(D / 's.cfg'), 'ROOD_PLUGIN_DATA': str(D / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None}); g.sock.settimeout(120); u8 = lambda a: struct.unpack('<Q', bytes(g.read(a, 8)))[0]
    def shoot(part, n, keys={}):
        d = D / part; have = len(list(d.glob('*.ppm')))
        for v in range(have, have + n):
            p = d / f'{v:05}.ppm'; g.call('present_dump', path=str(p.resolve())); v - have in keys and g.call('input', buttons=[keys[v - have]], vsyncs=20 if keys[v - have] in ('up', 'down', 'left', 'right') else 3); g.run(1); P.rood_rpc.wait_for_file(p, 60)
    try:
        g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
        for _ in range(2): g.press('circle', vsyncs=3, settle=90)
        g.run(400); assert int.from_bytes(bytes(g.read(NM['pc_enh_reduced_flash'], 4)), 'little') == int(on), 'the option is not as asked'
        for part in want:
            shutil.rmtree(D / part, ignore_errors=True); (D / part).mkdir()
            if part == 'menu': shoot(part, 150, {5: 'triangle', 75: 'triangle'})
            elif part == 'gameover':
                a = u8(u8(NM['vs_battle_actors']) + 64); g.write(a + 24, struct.pack('<H', 0)); shoot(part, 240)
            else:
                z, r = ROOMS[part]; a = g.call('room_goto', zone=z, room=r, enemies=False, scripts=False); assert a.get('ok'), a; there = 0
                for _ in range(8):   # (the leaving, the black and the coming in; then a few steps)
                    shoot(part, 40, {20: 'up'} if there else {}); s = g.state(); there += (s.get('zone'), s.get('room')) == (z, r)
                    if there > 3: break
                assert there, 'never arrived'
            s = g.state(); print(f'{time.time() - T:.0f}s', part, len(list((D / part).glob('*.ppm'))), 'pictures', s.get('zone'), s.get('room'), 'game over' if s.get('game_over') else '', flush=True)
    except BaseException as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 600)); return 1
    finally: P.finish(g)
def compare():
    import numpy as np; from flash_count import load; from concurrent.futures import ThreadPoolExecutor
    least = next((int(a[6:]) for a in sys.argv if a.startswith('least=')), None); worst = 0; bad = 0
    cells = lambda p: (lambda a: a[:a.shape[0] // 5 * 5, :a.shape[1] // 8 * 8].reshape(5, a.shape[0] // 5, 8, -1, 3).mean((1, 3)))(load(p))
    for part in PARTS:
        A, B = (np.array(list(ThreadPoolExecutor(2).map(cells, sorted((O / o / part).glob('*.ppm'))))) for o in ('0', next((a[3:] for a in sys.argv if a.startswith('on=')), '1')))
        if not len(A) or not len(B): print(part, 'NOT FILMED'); bad += 1; continue
        best = min(((float(np.abs(A[max(0, s):][:n] - B[max(0, -s):][:n]).mean()), abs(s), s) for s in range(-6, 7) for n in [min(len(A) - max(0, s), len(B) - max(0, -s))])); s = best[2]   # (the two runs may lie a few pictures apart)
        n = min(len(A) - max(0, s), len(B) - max(0, -s)); d = A[max(0, s):][:n] - B[max(0, -s):][:n]; held = d.max((1, 2, 3)) > .04; run = top = at = 0
        for i, h in enumerate(held):
            run = run + 1 if h else 0
            if run > top: top, at = run, i - run + 1
        up = float(np.diff(A.mean((1, 2, 3))).max()); worst = max(worst, top)
        print(f'{part}: {n} pictures (shift {s}), darkest {A.mean((1, 2, 3)).min():.2f}, brightest {A.mean((1, 2, 3)).max():.2f}, quickest rise {up:.3f}; held back in {int(held.sum())} pictures, longest {top} from picture {at}, by at most {float(d.max()):.2f}')
    if least and worst < least: print('CHECK: this test would not notice a faulty filter'); bad += 1
    return bad
if __name__ == '__main__': sys.exit(bool({'film': film, 'compare': compare}[sys.argv[1]]()))
