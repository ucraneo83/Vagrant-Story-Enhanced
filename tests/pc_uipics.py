"""The System menu as the player sees it: its list, the page Accessibility, Reduced flashing and God mode switched on and off there. Pictures in game/PC-tests/uipics. usage: pc_uipics.py PORT CARD"""
import sys, pathlib, json, shutil, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
R = pathlib.Path(__file__).resolve().parents[1]; O = P.OUTDIR / 'uipics'; shutil.rmtree(O, ignore_errors=True); (O / 'pd/enhanced.look').mkdir(parents=True); (O / 'pd/enhanced.look/settings.json').write_text('{"look": "remastered", "quality": "handheld"}'); bad = 0
(O / 's.cfg').write_text((R / 'pc/defaults/handheld.cfg').read_text() + 'ui_scale 100\nui_text_min 2.2\n')
g = P.start('uip', card=sys.argv[2], port=int(sys.argv[1]), fast=True, window='1280x800', wait=150, env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': 'xbox', 'ROOD_GI': None}); g.sock.settimeout(120)
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; flash = lambda: int.from_bytes(bytes(g.read(NM['pc_enh_reduced_flash'], 4)), 'little')
def pic(n):
    p = O / f'{n}.ppm'; g.call('present_dump', path=str(p.resolve())); g.run(3); P.rood_rpc.wait_for_file(p, 30); L = g.call('ui_menu').get('layout') or {}; print(n, {k: L[k] for k in ('offscreen', 'overlaps', 'clipped') if L.get(k)}, flush=True)
def check(what, ok):
    global bad; bad += not ok; print(what, 'ok' if ok else 'WRONG', flush=True)
try:
    g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); check('off by itself', flash() == 0); g.press('triangle', vsyncs=3, settle=60)
    for _ in range(12):
        if g.call('ui_menu').get('tab') == 'system': break
        g.press('r1', vsyncs=3, settle=30)
    for _ in range(4): g.press('down', vsyncs=2, settle=8)
    g.run(20); pic('list')
    for _ in range(4): g.press('down', vsyncs=2, settle=8)
    g.run(20); g.press('circle', vsyncs=3, settle=40); pic('accessibility_off')
    g.press('right', vsyncs=3, settle=30); check('switched on in the menu', flash() == 1); pic('accessibility_on')
    g.press('left', vsyncs=3, settle=30); check('switched off again', flash() == 0); g.press('right', vsyncs=3, settle=30); kept = False
    for _ in range(40):   # (written a second after the last change, by the clock: this game runs faster than that)
        g.run(6); time.sleep(.1)
        try: kept = 'enh_reduced_flash 1' in (O / 's.cfg').read_text()
        except OSError: pass   # (being written just now)
        if kept: break
    check('kept in the settings file', kept)
    god = lambda: int.from_bytes(bytes(g.read(NM['pc_enh_god'], 4)), 'little'); check('God mode off by itself', god() == 0)
    for _ in range(2): g.press('down', vsyncs=2, settle=8)
    g.press('right', vsyncs=3, settle=30); check('God mode switched on', god() == 1); pic('god_on'); g.press('left', vsyncs=3, settle=30); check('God mode switched off', god() == 0)
    print('all as expected' if not bad else 'WRONG')
except BaseException as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 600))
finally: P.finish(g)
