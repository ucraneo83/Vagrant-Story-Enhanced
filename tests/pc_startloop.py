"""Starts story scenes over and over and checks each time that the interface's pictures (letters, bubble paper, effects) reached the texture memory.
usage: pc_startloop.py PORT STARTS [vulkan|null] [SEED] [mode=seek+dump+delay] [only=ID,ID far=FRAMES]"""
import sys, pathlib, json, time, random; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port, n = int(sys.argv[1]), int(sys.argv[2]); random.seed(int(sys.argv[4]) if len(sys.argv) > 4 else port); R = pathlib.Path(__file__).resolve().parents[1]
O = P.OUTDIR / f'startloop{port}'; O.mkdir(exist_ok=True); cfg = O / 'settings.cfg'; cfg.write_text((R / 'pc/defaults/handheld.cfg').read_text() + 'cutscene_auto_advance 1\ncutscene_dialogue_hold 14\n')
g = P.start(f'sl{port}', port=port, fast=True, window='480x300', env={'ROOD_SETTINGS': str(cfg), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None} | ({'ROOD_RENDERER': 'null'} if 'null' in sys.argv else {})); g.sock.settimeout(120); cs = lambda **k: g.call('cutscene', **k)
S = [s['id'] for s in json.load(open(P.ROOT / 'pc/assets/cutscenes/story.json'))['scenes'] if not s['skip'] and s['start'] == 'entry']; T = time.time(); bad = 0; prev = None; D = .5
ONLY = next((a[5:].split(',') for a in sys.argv if a.startswith('only=')), [])
FAR = next((int(a[4:]) for a in sys.argv if a.startswith('far=')), 0)
SPAN = next((tuple(map(float, a[5:].split("-"))) for a in sys.argv if a.startswith("span=")), (0, .12))  # the delays tried, seconds
MODE = next((a[5:] for a in sys.argv if a.startswith('mode=')), 'plain')
def wait():
    while cs().get('busy'): time.sleep(.01)
def filled(x, y, w, h): return sum(c != '0' for c in g.call('texmem', x=x, y=y, w=w, h=h)['hex'])
try:
    g.wait_title(timeout=170)
    for i in range(n):
        if 'delay' in MODE: D = round(random.uniform(*SPAN), 4); g.lua(f'rood.settings.set("load_screen_delay", {D})', plugin='enhanced.look')  # "Now loading" comes at another moment of each load
        sc = random.choice(S if i % 2 or not ONLY else ONLY); time.sleep(random.random() * .3); cs(action='start', scene=sc); t = time.time()
        while cs().get('busy') and time.time() - t < 120: time.sleep(.01)
        if MODE != 'plain':  # as the scene recorder does: pause, skip on, a picture, a step
            cs(action='pause'); wait(); f = cs()['frame']
            if 'seek' in MODE: cs(action='seek', frame=f + (FAR if FAR and sc in ONLY else random.choice((20, 97, 250)))); wait()
            if 'dump' in MODE: p = O / 'p.ppm'; g.call('present_dump', path=str(p.resolve())); cs(action='step', frames=1); wait(); P.rood_rpc.wait_for_file(p, 60)
        else: time.sleep(random.random() * 1.0)
        a, b, c = filled(768, 0, 64, 64), filled(832, 0, 64, 64), filled(448, 256, 64, 64)
        if min(a, b, c) < 100: bad += 1; print(f'{time.time() - T:.0f}s start {i} {sc} after {prev} (delay {D}) MISSING {a} {b} {c}', flush=True); (O / f'bad{bad}.log').write_bytes(pathlib.Path(g.log).read_bytes()[-400000:])
        prev = sc
    print(f'{time.time() - T:.0f}s {n} starts, {bad} without the interface pictures')
except BaseException as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 500))
finally: P.finish(g)
