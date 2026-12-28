"""Start during the opening film: its song goes on over the title menu, and must not break up there. Real speed, the sound on its own
thread as with a sound card (SDL's disk driver takes the samples), so a stall of the game shows. Finds the
silences in what was heard and how often the song's reserve was empty. usage: pc_film_skip.py [port] [window|deck] [seconds of film]
deck: the Handheld look, 1280x800. VS_STALL=ms: the game also stops that long once a second after Start, as on a busier computer"""
import sys, os, pathlib, time, array; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port = int(sys.argv[1]) if len(sys.argv) > 1 else 47441; how = sys.argv[2] if len(sys.argv) > 2 else 'window'; film = float(sys.argv[3]) if len(sys.argv) > 3 else 8
raw = P.OUTDIR / f'film_skip{port}.raw'; raw.unlink(missing_ok=True)
deck = {}; stall = int(os.environ.get('VS_STALL', 0))
if how == 'deck':
    import json; D = P.OUTDIR / f'film_skip_deck{port}'; (D / 'pd/enhanced.look').mkdir(parents=True, exist_ok=True); (D / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': 'remastered', 'quality': 'handheld'}))
    (D / 'settings.cfg').write_text((pathlib.Path(__file__).resolve().parents[1] / 'pc/defaults/handheld.cfg').read_text()); deck = {'ROOD_SETTINGS': str(D / 'settings.cfg'), 'ROOD_PLUGIN_DATA': str(D / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None}
g = P.start(f'film_skip{port}', port=port, movies=True, window='1280x800' if how == 'deck' else '640x400', env={**deck, 'ROOD_AUDIO': None, 'SDL_AUDIO_DRIVER': 'disk', 'SDL_AUDIO_DISK_OUTPUT_FILE': str(raw)})
spu = lambda: g.call('spu'); size = lambda: raw.stat().st_size // 4 if raw.exists() else 0; T = time.time(); marks = {}; speed = []
def watch(name, secs):
    t = time.time(); L = []; v = g.status()['vsync']
    n = 0
    while time.time() - t < secs:
        L.append(spu()['xa_cd_pending']); time.sleep(.01)
        if stall and name != 'film' and time.time() - t > n: n += 1; g.pause(); time.sleep(stall / 1000); g.pause(False)
    speed.append((g.status()['vsync'] - v) / (time.time() - t))
    print(f'{name}: reserve empty in {sum(x == 0 for x in L)} of {len(L)} looks, least {min(L) / 44.1:.0f} ms, middle {sorted(L)[len(L) // 2] / 44.1:.0f} ms, {(g.status()["vsync"] - v) / (time.time() - t):.1f} fields/s', flush=True)
try:
    while not spu()['xa_cd_pending']:
        if time.time() - T > 90: raise SystemExit('FAIL the film did not start')
        time.sleep(.05)
    time.sleep(1); watch('film', film); marks['start'] = size(); g.call('input', buttons=['start'], vsyncs=4); watch('after start', 3); watch('menu', float(os.environ.get('VS_MENU', 8))); marks['end'] = size(); P.shot(g, 'menu')
    g.call('input', buttons=['circle'], vsyncs=4); t = time.time()  # New Game: the song stops, and nothing fetches it again
    while spu()['xa_cd_pending'] and time.time() - t < 5: time.sleep(.02)
    took = time.time() - t; time.sleep(.5); gone = not spu()['xa_cd_pending']; print(f'New Game: song {"gone" if gone else "STILL THERE"} after {took:.1f} s', flush=True)
finally: P.finish(g)
a = array.array('h', raw.read_bytes()[:marks['end'] * 4]); quiet = []; run = 0
for i in range(0, len(a) - 1, 2):
    if abs(a[i]) < 3 and abs(a[i + 1]) < 3: run += 1
    else:
        if run >= 220: quiet.append(((i // 2 - run - marks['start']) / 44100, run / 44.1))
        run = 0
if run >= 220: quiet.append(((len(a) // 2 - run - marks['start']) / 44100, run / 44.1))
near = lambda a, b: [(round(s, 2), round(l)) for s, l in quiet if a < s <= b]
print('silences of 5 ms and more (seconds from Start, length in ms): during the film', near(-film, -.2)[:20], '| after Start', near(-.2, 1e9)[:40])
print('CHECK: the game did not run at its normal speed' if min(speed) < 30 or max(speed) > 70 else 'all as expected' if gone and not near(-.2, 1e9) else 'WRONG: the song breaks up' if gone else 'WRONG: the song does not stop')
