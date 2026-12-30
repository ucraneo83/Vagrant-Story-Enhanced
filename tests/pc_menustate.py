"""A save state (the option Save states) made while a menu is open must bring the menu back, and closing it must lead back to the room: loaded in the same game, and in a game started afresh from the title screen,
as a player does it. And a state made in the room, loaded while the menu is open, must show the room. Uses slot 10 through the variable a press of the button sets, and removes that file afterwards.
usage (Windows, graphics): pc_menustate.py PORT menu[:PAGE[+]]|loot|container [handheld|...]   menu:lea_monde = that page, menu:lea_monde+ = and Circle pressed there (the map; system+ the save screen)"""
import sys, pathlib, json, os; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port, what = int(sys.argv[1]), sys.argv[2]; q = sys.argv[3] if len(sys.argv) > 3 else 'handheld'; what, _, page = what.partition(':'); go = page.endswith('+'); O = P.OUTDIR / f'ms_{what}{page}'; page = page.strip('+'); (O / 'pd/enhanced.look').mkdir(parents=True, exist_ok=True); bad = 0; F = P.ROOT / 'pc/save/states/slot10.snap'
if F.exists(): raise SystemExit('slot 10 is in use: nothing done')
(O / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': 'remastered', 'quality': q})); (O / 's.cfg').write_text(pathlib.Path(f'pc/defaults/{q}.cfg').read_text())
E = [(l.split()[-1], int(l.split()[0], 16)) for l in open(P.NM) if len(l.split()) == 3]; home = dict(E)['pc_save_states']; at = lambda n: min((a for k, a in E if k == n), key=lambda a: abs(a - home))
def start(tag):
    g = P.start(f'ms_{what}_{tag}', card='game/PC-card-copy.mcd', port=port, fast=True, wait=170, window='640x400', env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': 'xbox', 'ROOD_GI': None, 'SDL_VIDEO_DRIVER': 'offscreen'})
    g.sock.settimeout(100); g.wait_title(timeout=170); g.pause(); return g
def pic(g, n):
    p = O / f'{n}.ppm'; p.unlink(missing_ok=True); g.call('present_dump', path=str(p.resolve())); g.run(2); P.rood_rpc.wait_for_file(p, 20); return p.read_bytes().split(b'\n', 3)[3]
def ask(g, k): g.write(at('slot'), (10).to_bytes(4, 'little')); g.write(at('request'), k.to_bytes(4, 'little')); g.run(4)   # 1 save, 2 load
def check(name, a, b):
    global bad; d = sum(abs(x - y) for x, y in zip(a[::7], b[::7])) / len(a[::7]); m = sum(b[::7]) / len(b[::7]); ok = d < 6 and m > 4; bad += not ok; print(f'{name}: differs by {d:.1f} of 255, brightness {m:.1f} (saved picture {sum(a[::7]) / len(a[::7]):.1f})', 'ok' if ok else 'WRONG', flush=True)
def close():
    for _ in range(3): g.press('cross', vsyncs=3, settle=60)
    g.run(150)
def show():
    if what == 'menu':
        g.press('triangle', vsyncs=3, settle=90)
        for _ in range(12):
            if page and g.call('ui_menu').get('tab') != page: g.press('r1', vsyncs=3, settle=40)
        if go: g.press('circle', vsyncs=3, settle=60)
        print('page', g.call('ui_menu').get('tab'), g.call('ui_menu').get('tabs'))
    else: print(g.call('chest', open=0) if what == 'loot' else g.call('container'))
    g.run(400)
g = None
try:
    g = start('a'); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400)
    if what != 'menu': g.call('room_goto', zone=9, room=16, enemies=False, cell=[5, 0, 3, 0]); g.run(1300)
    for _ in range(6): g.run(60); f = pic(g, '0_room')          # (the light of a room comes in with the frames drawn, and a fast run draws few)
    f = pic(g, '0_room'); ask(g, 1); g.run(180); show(); w = pic(g, '1_saved'); print('(the menu differs from the room by', round(sum(abs(x - y) for x, y in zip(f[::7], w[::7])) / len(f[::7]), 1), ')')
    ask(g, 2); g.run(200); check('the room, loaded while the menu was open', f, pic(g, '2_room_again'))
    show(); a = pic(g, '1_saved'); ask(g, 1); g.run(180); print('slot file', F.stat().st_size); close(); r = pic(g, '3_closed')
    ask(g, 2); g.run(200); check('the menu, loaded in the same game', a, pic(g, '4_same_game')); close(); check('the room after closing it', r, pic(g, '5_same_closed')); print(P.log_tail(g, 200)); P.finish(g)
    g = start('b'); ask(g, 2); g.run(200); check('the menu, loaded from the title screen of a new game', a, pic(g, '6_new_game')); close(); check('the room after closing it', r, pic(g, '7_new_closed')); print(P.log_tail(g, 200))
    print('all as expected' if not bad else f'{bad} WRONG')
except Exception as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 600) if g else '')
if g: P.finish(g)
F.unlink(missing_ok=True)
