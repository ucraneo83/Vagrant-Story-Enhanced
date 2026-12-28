"""Pictures of the modern menus, about a minute a part, with the game's own layout check. usage: pc_menupics.py PORT tabs|gear|auto|save|system|other|loot|cont|open [WxH] [KEY=VALUE]   open: the menu opening, picture by picture (a flash shows)"""
import sys, pathlib, json, shutil; sys.path.insert(0, 'tests'); import pc_game as P
port = int(sys.argv[1]); what = sys.argv[2]; size = next((a for a in sys.argv[3:] if 'x' in a and '=' not in a), '1280x800'); O = P.OUTDIR / f'pg_{what}'; shutil.rmtree(O, ignore_errors=True); (O / 'pd/enhanced.look').mkdir(parents=True)
(O / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': 'remastered', 'quality': 'handheld'})); (O / 's.cfg').write_text(pathlib.Path('pc/defaults/handheld.cfg').read_text() + 'ui_scale 100\nui_text_min 2.2\n' + ''.join(a.replace('=', ' ') + '\n' for a in sys.argv[3:] if '=' in a))
g = P.start(f'pgrun{port}', card='game/PC-card-copy.mcd', port=port, fast=True, wait=120, window=size, env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': 'xbox', 'ROOD_GI': None}); g.sock.settimeout(100)
def pic(n):
    p = O / f'{n}.ppm'; g.call('present_dump', path=str(p.resolve())); g.run(2); P.rood_rpc.wait_for_file(p, 20); L = (g.call('ui_menu') or {}).get('layout') or {}
    print(n, {k: L.get(k) for k in ('offscreen', 'overlaps', 'clipped', 'first_clipped', 'first_overlap') if L.get(k)}, flush=True)
def go(t):
    for _ in range(12):
        if g.call('ui_menu').get('tab') == t: return
        g.press('r1', vsyncs=2, settle=25)
p = lambda b, s=40: g.press(b, vsyncs=2, settle=s)
try:
    g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400)
    if what == 'auto':                                   # three more weapons, a shield, gloves and a helm with random values
        import struct, random; R = random.Random(3); NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; I = NM['vs_main_inventory']; rd = lambda a, n: bytearray(bytes(g.read(a, n))); s8 = lambda lo, hi, n: struct.pack(f'{n}b', *[R.randint(lo, hi) for _ in range(n)])
        for k, (cat, ty) in enumerate(((3, 2), (1, 3), (4, 1)), 1):
            b = rd(I + 0x280, 44); b[0:4] = bytes([20 + k, 20 + k, 28, cat]); struct.pack_into('<4H', b, 4, 10000, 100, 9000, 0); b[12:15] = s8(2, 20, 3); b[16] = b[16] & ~3 | ty; b[24:30] = s8(-9, 15, 6); b[32:39] = s8(-9, 15, 7); b[42] = b[43] = k + 1; g.write(I + 0x280 + 44 * k, bytes(b)); q = rd(I + 0x540, 16); struct.pack_into('<HH', q, 12, k + 1, k + 1); g.write(I + 0x540 + 16 * k, bytes(q)); w = rd(I, 32); w[0:4] = bytes([k + 1, k + 1, k + 1, 0]); w[4:8] = bytes(4); w[8] = 9 + k; g.write(I + 32 * k, bytes(w))
        s = bytearray(48); s[0] = 1; s[4:8] = bytes([127, 1, 102, 1]); struct.pack_into('<4H', s, 8, 5000, 50, 4000, 0); s[17:20] = s8(1, 9, 3); s[24:30] = s8(-5, 9, 6); s[32:39] = s8(-5, 9, 7); struct.pack_into('<H', s, 40, 3); s[43] = 1; g.write(I + 0x100, bytes(s))
        for k, fr in enumerate((0, 2, 5)): a = rd(I + 0x640 + 40 * fr, 40); a[13:16] = s8(1, 9, 3); a[20:26] = s8(-6, 9, 6); a[28:35] = s8(-6, 9, 7); a[38] = 0; a[39] = 7 + k; g.write(I + 0x640 + 40 * (6 + k), bytes(a))
        press = p; g.press('triangle', vsyncs=3, settle=70); go('equipment'); press('circle', 40); pic('weapon0')
        for k in (1, 2, 3): press('down', 30); pic(f'weapon{k}')
        press('cross', 30); press('down'); press('down'); press('circle', 40); pic('arm0'); press('down', 30); pic('arm1'); press('down', 30); pic('arm2'); press('cross', 30); press('l2', 40); pic('auto0')
        for k in (1, 2, 3, 5, 8): press('down', 20) if k < 4 else [press('down', 20) for _ in range(2 if k == 5 else 3)]; pic(f'auto{k}')
        press('circle', 90); pic('auto_on'); press('square', 90); pic('auto_back'); raise SystemExit
    if what == 'lootopen':                               # a chest's menu as it comes up
        g.call('room_goto', zone=9, room=16, enemies=False, cell=[5, 0, 3, 0]); g.run(500); print(g.call('chest', open=0)); g.run(90); n = 0
        for t in range(260):
            if g.call('ui_menu').get('loot') or (g.call('ui_menu').get('layout') or {}).get('texts', 0) > 5 and t > 20: pic(f'{n:02}'); n += 1
            else: g.run(2)
            if n >= 14: break
        raise SystemExit
    if what in ('loot', 'cont'):
        g.call('room_goto', zone=9, room=16, enemies=False, cell=[5, 0, 3, 0]); g.run(500); print(g.call('chest') if what == 'loot' else g.call('container'))
        if what == 'loot': print(g.call('chest', open=0)); g.run(400)
        else: g.run(150)
        pic('open')
        for b in (['circle', 'down', 'circle', 'cross', 'triangle'] if what == 'loot' else ['circle', 'circle', 'circle', 'down', 'square', 'r2', 'circle', 'cross']): p(b, 90); pic(f'{len(list(O.glob("*.ppm"))):02}_{b}')
        raise SystemExit
    if what == 'open':
        g.call('input', buttons=['triangle'], vsyncs=2)
        for k in range(26): pic(f'{k:02}')
        raise SystemExit
    g.press('triangle', vsyncs=3, settle=70); T = [x.get('title') if isinstance(x, dict) else x for x in g.call('ui_menu')['tabs']]
    if what == 'tabs':
        for i, t in enumerate(T): go(t); pic(f'{i}_{t}'); p('down'); p('down'); pic(f'{i}_{t}_down')
    if what == 'gear':
        go(T[1]); p('circle'); pic('equip_list'); p('cross'); go(T[2])
        for i in range(8): pic(f'items{i}'); p('circle'); pic(f'items{i}_open'); p('cross', 25); (g.call('ui_menu').get('tab') or p('triangle', 60)); go(T[2]); p('r2')
    if what == 'save':
        go(T[-1]); p('up', 10)
        for _ in range(30):
            if (g.call('ui_menu').get('system') or {}).get('item') == 'data': break
            p('up', 6)
        p('circle'); pic('data'); p('circle', 60); p('circle', 150); pic('load'); p('circle', 90); pic('load_ask')
    if what == 'system':
        go(T[-1])
        for i in range(9): pic(f'sys{i}'); p('right', 25); p('down', 10); pic(f'sys{i}_page'); p('cross', 20); p('down', 10)
    if what == 'other':
        go(T[5]); p('circle', 200); pic('map'); p('cross', 120); g.call('ui_menu').get('tab') or p('triangle', 60); go(T[-1]); p('up', 10)
        for w in ('score', 'manual'):
            for _ in range(30):
                if w in str((g.call('ui_menu').get('system') or {}).get('item')): break
                p('down', 6)
            print(w, (g.call('ui_menu').get('system') or {}).get('item')); p('circle', 90); pic(w)
            for i in range(4): p('r1', 40); pic(f'{w}{i}')
            p('cross', 60); g.call('ui_menu').get('tab') or p('triangle', 60); go(T[-1])
except SystemExit: pass
except BaseException as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 500))
finally: P.finish(g)
