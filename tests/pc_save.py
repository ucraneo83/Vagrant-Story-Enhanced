"""PC version, no graphics: save on a save circle through the game's own menu, quit, start again, Continue, compare. usage: pc_save.py CARD PORT"""
import sys, struct, pathlib, time, shutil, json; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; keep = P.OUTDIR / f'saves{sys.argv[2]}'; shutil.rmtree(keep, ignore_errors=True); T = time.time()
def begin(n): g = P.start(f'save{sys.argv[2]}_{n}', card=sys.argv[1], port=int(sys.argv[2]) + n, fast=True, env={'ROOD_RENDERER': 'null', 'ROOD_SAVE_DIR': str(keep)}); g.sock.settimeout(60); g.wait_title(timeout=100); g.pause(); return g
rd = lambda g, a, k: bytes(g.read(NM[a] if isinstance(a, str) else a, k)); u = lambda b: int.from_bytes(b, 'little'); files = lambda: {str(p.relative_to(keep)): p.stat().st_mtime_ns for p in keep.rglob('*.json')} if keep.exists() else {}
stats = lambda g: u(rd(g, u(rd(g, 'vs_battle_actors', 8)) + 64, 8))
def data_menu(g):
    g.press('triangle', vsyncs=3, settle=60)
    for _ in range(16):
        if u(rd(g, 'vs_battle_submenuStates', 4)) == 6: break
        g.press('down', vsyncs=3, settle=10)
    g.press('circle', vsyncs=3, settle=170); return u(rd(g, 'vs_menu_saveLocationId', 4))
try:
    g = begin(0); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); g.call('room_goto', zone=9, room=16, cell=[5, 0, 3, 0], block_saves=False); g.run(300); spot = data_menu(g)      # the first Circle of Magic
    print(f'{time.time() - T:.0f}s on save circle number', spot)
    s = stats(g); g.write(s + 24, struct.pack('<h', 222)); g.write(NM['vs_main_inventory'] + 8, bytes([10, 11, 12, 0xE7])); inv = rd(g, 'vs_main_inventory', 0x8C0); before = files()
    for k in range(10):
        g.press('circle', vsyncs=3, settle=170)
        if files() != before: break
        if k == 2: g.press('up', vsyncs=3, settle=20)
    g.run(400); after = files(); new = [f for f in after if before.get(f) != after[f]]; print(f'{time.time() - T:.0f}s written', new, 'after', k + 1, 'presses'); P.finish(g)
    g = begin(1); g.press('start', vsyncs=4, settle=120)
    for _ in range(6):
        g.press('circle', vsyncs=3, settle=200)
        if g.state().get('player'): break
    g.run(200); hp = struct.unpack('<h', rd(g, stats(g) + 24, 2))[0]; got = rd(g, 'vs_main_inventory', 0x8C0); st = g.state(); print(f'{time.time() - T:.0f}s loaded: room', st['zone'], st['room'], 'HP', hp, 'the whole bag the same', got == inv, 'weapon name', got[8:12].hex())
    ok = bool(new) and st['room'] == 16 and got == inv and 222 <= hp <= 240; print('all as expected' if ok else 'WRONG')
except Exception as x: import traceback; traceback.print_exc(); ok = False
P.finish(g); sys.exit(not ok)
