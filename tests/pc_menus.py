"""PC version: the entry Settings in the original's Option screen opens the settings panel (enh_panel.c); one change of ours is switched off and on again there; and the Break Art prices in the game's own menu; (without "null") as pictures.
 usage: pc_menus.py CARD PORT [null]"""
import sys, pathlib, json, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
null = len(sys.argv) > 3; g = P.start(f'menus{sys.argv[2]}', card=sys.argv[1], port=int(sys.argv[2]), fast=True, wait=170, env={'ROOD_SCALE': '2', 'ROOD_RENDERER': 'null' if null else 'vulkan'}); g.sock.settimeout(60); T = time.time()
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; i32 = lambda n: int.from_bytes(bytes(g.read(NM[n], 4)), 'little', signed=True); KEYS = ['damage_floor', 'spell_floor', 'risk', 'chain', 'break_arts', 'wear', 'pp_drain']
def screen(n):
    if null: return
    g.pause(False); time.sleep(1.5); g.pause()          # the window shows the last frames only while the game runs
    try: g.present_screenshot(str(g.out / f'{n}.ppm'), timeout=30)
    except Exception as x: None if (g.out / f'{n}.capture.ppm').exists() else print('no picture', n, x)
opt = lambda: g.call('options')['classic']; press = lambda b, s=8: g.press(b, vsyncs=2, settle=s)
def wait(s):
    for _ in range(300):
        o = opt()
        if o['screen'] == s and o['ready']: return o
        g.run(2)
    raise TimeoutError(f'{s}: ' + json.dumps(opt())[:200])
def top(cmd):
    for _ in range(16):
        if i32('vs_battle_submenuStates') == cmd: return
        press('down', 10)
    raise TimeoutError('top level')
try:
    g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(500); press('triangle', 40); top(7); press('circle'); o = wait('list'); print('entries', o['entries'], 'labels cut', [c for c in o['cut'] if c]); want = 9 + o['entries'].index('settings')
    while wait('list')['list_focus'] != want: press('down')
    text = lambda: bytes(g.read(NM['pc_enh_panel_text'], 256)).split(b'\0')[0].decode('latin-1').split('|')
    def tap(b):   # a button of the panel; the game stands still meanwhile
        g.write(NM['pc_enh_test_buttons'], b.to_bytes(4, 'little'))
        for _ in range(100):
            time.sleep(.02)
            if not i32('pc_enh_test_buttons'): break
        time.sleep(.08)
    def row(label):
        for _ in range(60):
            if i32('pc_enh_menu_open') != 1: raise RuntimeError('the panel is not open')
            if not null and text()[1:2] == [label]: return
            if null and seek(label): return
            tap(2)
        raise RuntimeError('no row ' + label)
    at = [0]
    def seek(label):   # without a picture the panel writes no text: by its place
        at[0] += 1; return at[0] > {'Game options': 5, 'Enhanced balance': 1, 'Minimum damage': 0}[label]
    g.call('input', buttons=['circle'], vsyncs=2); g.pause(False); time.sleep(1.5); is_open = i32('pc_enh_menu_open') == 1; print('Settings opens the panel', 'ok' if is_open else 'WRONG')
    for label in ('Game options', 'Enhanced balance'): at[0] = 0; row(label); tap(16)
    a = [i32('pc_enh_' + k) for k in KEYS]; tap(8); b = [i32('pc_enh_' + k) for k in KEYS]; tap(4); c = [i32('pc_enh_' + k) for k in KEYS]; print('switching the first row:', a, b, c, 'ok' if b[0] != a[0] == c[0] and a[1:] == b[1:] else 'WRONG')
    for _ in range(3): tap(32)
    print('the panel closes', 'ok' if not i32('pc_enh_menu_open') else 'WRONG'); g.pause()
    if len(sys.argv) > 4: raise SystemExit
    press('cross', 60); print('back', opt()['screen'], f'{time.time() - T:.0f}s')
    # Break Arts: every art learned, so that the list shows its prices
    for i in range(184, 224): at = NM['vs_main_actions'] + 52 * i + 13; g.write(at, bytes([bytes(g.read(at, 1))[0] | 0x80]))
    for k in range(10): g.write(NM['vs_main_artsStatus'] + k, b'\x04')
    for _ in range(3): press('cross', 40)
    press('triangle', 60); top(1); screen('top'); press('circle', 120); screen('arts1'); press('circle', 120); screen('arts2')
except Exception as x: print('STOPPED', type(x).__name__, x)
P.finish(g)
