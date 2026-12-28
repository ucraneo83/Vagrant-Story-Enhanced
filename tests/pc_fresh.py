"""The Windows play folder as a player starts it (its own defaults, copied): the look, real-time speed in rooms and a fight, sound. usage: pc_fresh.py CARD PORT [WINDOW]"""
import sys, shutil, pathlib, time, wave, struct; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
O = P.OUTDIR / f'freshcfg{sys.argv[2]}'; shutil.rmtree(O, ignore_errors=True); shutil.copytree(P.ROOT.parent.parent / 'pc/defaults', O / 'd'); shutil.copy(O / 'd/balanced.cfg', O / 'settings.cfg'); (O / 'plugin_data/enhanced.look').mkdir(parents=True); (O / 'plugin_data/enhanced.look/settings.json').write_text('{"look": "remastered", "quality": "balanced"}'); W = O / 'sound.wav'
g = P.start(f'fresh{sys.argv[2]}', card=sys.argv[1], port=int(sys.argv[2]), wait=120, window=sys.argv[3] if len(sys.argv) > 3 else '1920x1080', env={'ROOD_AUDIO': f'wav:{W}', 'ROOD_SETTINGS': str(O / 'settings.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'plugin_data'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None}); g.sock.settimeout(90); T = time.time(); say = lambda *a: print(f'{time.time() - T:4.0f}s', *a, flush=True)
def speed(n):
    g.pause(False); time.sleep(1.5); a, t = g.status(), time.time(); time.sleep(4); b, u = g.status(), time.time(); say(f"{n:26} game speed {100 * (b['vsync'] - a['vsync']) / (u - t) / 59.94:4.0f}%, pictures/s {(b['window_presents'] - a['window_presents']) / (u - t):3.0f}")
try:
    g.wait_title(timeout=170); say('title; look', g.lua('return rood.settings.get("plugin:enhanced.look/look") .. " " .. rood.settings.get("plugin:enhanced.look/quality")', plugin='enhanced.look')['results'], [l for l in P.log_tail(g, 99999).splitlines() if 'own mix' in l]); speed('title'); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(300)
    for z, r in ((9, 0), (9, 3), (13, 0), (15, 6), (48, 4)):
        if (z, r) != (9, 0): g.call('room_goto', zone=z, room=r, enemies=True); g.run(500)
        s = g.state(); speed(f"room {s['zone']}/{s['room']}, {len(s['actors'])} actors"); g.pause()
except Exception as x: say('STOPPED', type(x).__name__, x)
P.finish(g)
try:
    w = wave.open(str(W)); n = w.getnframes(); d = struct.unpack(f'<{n * w.getnchannels()}h', w.readframes(n)); step = w.getframerate() * w.getnchannels() * 5; print('sound', w.getframerate(), 'Hz', round(n / w.getframerate()), 's; loudest per 5 s', [max(map(abs, d[i:i + step:7])) for i in range(0, len(d) - step, step)][:24])
except Exception as x: print('sound file', x, [p.name for p in O.iterdir()])
