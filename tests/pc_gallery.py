"""Windows version with graphics: pictures and real-time speed of the looks and quality levels. usage: pc_gallery.py CARD PORT [WINDOW]"""
import sys, pathlib, json, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
cfg = P.OUTDIR / f'gallery{sys.argv[2]}.cfg'; cfg.write_text('internal_resolution 1\naa off\nlighting_preset original\n'); g = P.start(f'gallery{sys.argv[2]}', card=sys.argv[1], port=int(sys.argv[2]), wait=170, fast=True, window=sys.argv[3] if len(sys.argv) > 3 else '1920x1080', env={'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None, 'ROOD_SETTINGS': str(cfg)}); g.sock.settimeout(90); T = time.time(); say = lambda *a: print(f'{time.time() - T:4.0f}s', *a, flush=True)
def look(l, q): r = g.lua(f'rood.settings.set("plugin:enhanced.look/quality", "{q}") rood.settings.set("plugin:enhanced.look/look", "{l}")', plugin='enhanced.look'); assert r['ok'], r
def picture(n):
    try: g.present_screenshot(str(g.out / f'{n}.ppm'), timeout=30)
    except Exception as x: None if (g.out / f'{n}.capture.ppm').exists() else say('no picture', n, x)
def speed(n):
    g.pause(False); time.sleep(3); a, t = g.status(), time.time(); time.sleep(4); b, u = g.status(), time.time(); say(n, 'game speed %.0f%%, pictures/s %.0f' % (100 * (b['vsync'] - a['vsync']) / (u - t) / 59.94, (b['window_presents'] - a['window_presents']) / (u - t)))
try:
    g.wait_title(timeout=170); g.pause(); say('title'); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400)
    g.call('system', fast=False) if False else None
    for room in (None, 3):
        if room: g.call('room_goto', zone=9, room=room, enemies=True, cell=[2, 0, 14, 0]); g.run(600)
        for l, q in (('original', 'balanced'), ('remastered', 'handheld'), ('remastered', 'balanced'), ('remastered', 'fine'), ('remastered', 'high')):
            look(l, q); g.run(30); speed(f'room {room or 0} {l} {q}'); picture(f'r{room or 0}_{l}_{q}'); g.pause()
    look('remastered', 'balanced'); g.run(30); g.press('triangle', vsyncs=3, settle=90)
    for k in range(6): g.pause(False); time.sleep(1); picture(f'menu{k}'); g.pause(); g.press('r1', vsyncs=3, settle=60)
except Exception as x: say('STOPPED', type(x).__name__, x)
P.finish(g)
