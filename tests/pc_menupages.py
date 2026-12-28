"""Every page of the modern menu at the Steam Deck's size with the Deck's settings: a picture each and the game's own layout check (cut, overlapping or off-screen text), with the focus on the first, a middle and the last row.
usage: pc_menupages.py PORT CARD [SIZE] [KEY=VALUE ...] [unlock]   unlock: all spells, Break Arts and battle abilities learned, only their two tabs, each entry of each list"""
import sys, pathlib, json, time, shutil; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
R = pathlib.Path(__file__).resolve().parents[1]; O = P.OUTDIR / f'menupages{sys.argv[1]}'; shutil.rmtree(O, ignore_errors=True); O.mkdir(parents=True); size = sys.argv[3] if len(sys.argv) > 3 and 'x' in sys.argv[3] else '1280x800'
UNLOCK = 'unlock' in sys.argv; extra = dict(a.split('=') for a in sys.argv[3:] if '=' in a); base = {'ui_scale': '100', 'ui_text_min': '2.2'} | extra
(O / 's.cfg').write_text((R / 'pc/defaults/handheld.cfg').read_text() + ''.join(f'{k} {v}\n' for k, v in base.items())); (O / 'pd/enhanced.look').mkdir(parents=True); (O / 'pd/enhanced.look/settings.json').write_text('{"look": "remastered", "quality": "handheld"}')
g = P.start(f'mp{sys.argv[1]}', card=sys.argv[2], port=int(sys.argv[1]), fast=True, window=size, env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': 'xbox', 'ROOD_GI': None}); g.sock.settimeout(120); n = 0
def pic(name):
    global n; n += 1; p = O / f"{n:03}_{name.replace('/', '-')}.ppm"; g.call('present_dump', path=str(p.resolve())); g.run(3); P.rood_rpc.wait_for_file(p, 30); L = g.call('ui_menu').get('layout') or {}
    print(f'{n:03} {name}', {k: L.get(k) for k in ('offscreen', 'overlaps', 'clipped', 'first_clipped', 'first_offscreen', 'first_overlap') if L.get(k)}, [round(x) for x in L.get('page', [])[:2]], flush=True)
def st(): return g.call('ui_menu')
try:
    g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400)
    if UNLOCK:
        A = next(int(l.split()[0], 16) for l in open(P.NM) if l.split()[-1] == 'vs_main_actions'); B = g.read(A, 256 * 52); B = bytes.fromhex(B['hex']) if isinstance(B, dict) else bytes(B); k = 0
        for i in range(256):
            if any(B[i * 52 + 28:i * 52 + 34]): g.write(A + i * 52 + 13, bytes([B[i * 52 + 13] | 128])); k += 1
        print('unlocked', k)
    g.press('triangle', vsyncs=3, settle=2)
    for k in range(4): pic(f'opening{k}')          # the menu as it comes up
    g.run(60); seen = []; T = [x.get('title') if isinstance(x, dict) else x for x in st().get('tabs') or []]
    for want in T:
        for _ in range(12):
            if st().get('tab') == want: break
            g.press('r1', vsyncs=3, settle=30)
        if st().get('tab') != want: print('tab not reached', want); continue
        seen.append(want); pic(f'tab_{want}')
        for _ in range(12): g.press('down', vsyncs=2, settle=6)
        g.run(20); pic(f'tab_{want}_down')
    if UNLOCK:
        for want in ('abilities', 'magick'):
            for _ in range(12):
                if st().get('tab') == want: break
                g.press('r1', vsyncs=3, settle=30)
            for sub in range(8):                    # its lists (L2, R2), top to end
                pic(f'{want}{sub}_top')
                for part in range(3):
                    for _ in range(9): g.press('down', vsyncs=2, settle=5)
                    g.run(20); pic(f'{want}{sub}_{part}')
                g.press('circle', vsyncs=2, settle=25); pic(f'{want}{sub}_open'); g.press('cross', vsyncs=2, settle=25)
                if st().get('tab') is None: g.press('triangle', vsyncs=3, settle=40)
                g.press('r2', vsyncs=2, settle=25)
        raise SystemExit
    print('tabs', [x.get('title') if isinstance(x, dict) else x for x in (st().get('tabs') or [])], 'seen', seen)
    sysst = lambda: st().get('system') or {}
    for _ in range(40):
        if sysst().get('item') == 'data': break
        g.press('up', vsyncs=2, settle=4)
    first = None
    for e in range(45):                             # System: each entry of the list, then its page's rows
        me = sysst().get('item'); g.press('right', vsyncs=2, settle=25); s = sysst()
        if s.get('mode') == 'page':
            pic(f'sys{e:02}_{me}_top'); rows = len(s.get('rows') or [1])
            for h in range(2):
                for _ in range(rows // 2 + h): g.press('down', vsyncs=2, settle=3)
                g.run(30); pic(f'sys{e:02}_{me}_{"middle" if h == 0 else "end"}')
            g.press('cross', vsyncs=2, settle=15)
        else: print('no page', me, s.get('mode'))
        g.press('down', vsyncs=2, settle=10); now = sysst().get('item')
        if now == me or (e and now == first): break
        first = first or me
except SystemExit: pass
except Exception as x: print('STOPPED', type(x).__name__, x)
P.finish(g)
