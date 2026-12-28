"""What each setting costs the graphics card: one session, GPU milliseconds per picture for each named combination (kept until changed), with the card's clock.
usage: pc_gpusteps.py CARD PORT WINDOW ROOMS(9/3,40/8) name:key=value,key=value ...   (VSE_EXE: another program in the play folder; settings: pc/defaults/handheld.cfg)"""
import sys, pathlib, time, json, subprocess; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
card, port, win, rooms = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4].split(','); R = pathlib.Path(__file__).resolve().parents[1]; O = P.OUTDIR / f'gs{port}'
D = O / 'pd/enhanced.look'; D.mkdir(parents=True, exist_ok=True); (D / 'settings.json').write_text(json.dumps({'look': 'remastered', 'quality': 'handheld'})); cfg = O / 's.cfg'; cfg.write_text((R / 'pc/defaults/handheld.cfg').read_text())
g = P.start(f'gsrun{port}', card=card, port=port, fast=True, wait=300, window=win, env={'ROOD_VK_DEVICE': __import__('os').environ.get('ROOD_VK_DEVICE'), 'ROOD_SETTINGS': str(cfg), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_PERF': '1', 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None}); g.sock.settimeout(200)
clock = lambda: subprocess.run(['nvidia-smi', '--query-gpu=clocks.gr,utilization.gpu', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.strip()
def cpu():
    """processor seconds the game has used so far (all threads)"""
    import ctypes as c; t = [c.c_uint64() for _ in range(4)]; c.windll.kernel32.GetProcessTimes(c.c_void_p(int(g.processes[0]._handle)), *[c.byref(x) for x in t]); return (t[2].value + t[3].value) / 1e7
def put(lines):
    for l in filter(None, lines.split(',')):
        k, v = l.split('='); 
        if k == 'enh_small_copy': g.call('settings', apply=f'{k} {v}'); continue  # (has no row in the menu)
        num = v in ('true', 'false') or v.replace('.', '', 1).isdigit(); r = g.lua(f'rood.settings.set("{k}", {v if num else chr(34) + v + chr(34)})'); None if r.get('ok') else print('  not set:', k, v, str(r.get('output'))[:200])
try:
    g.wait_title(timeout=300); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400)
    for room in rooms:
        z, r = map(int, room.split('/')); g.call('room_goto', zone=z, room=r, enemies=True) if room != '9/3' else g.call('room_goto', zone=9, room=3, enemies=True, cell=[2, 0, 14, 0]); g.run(500); print(f'--- room {room} window {win}', flush=True)
        for i, c in enumerate(sys.argv[5:]):
            name, _, lines = c.partition(':'); put(lines); g.pause(False); time.sleep(2.5); g.call('perf', reset=True); a, v = cpu(), g.status()['vsync']; time.sleep(4); d = g.call('perf'); a, v = cpu() - a, g.status()['vsync'] - v; k = clock(); g.pause()
            if i == 0:
                n = json.dumps(g.call('render_stats')); st = g.call('render_status') if 'render_status' in dir(g) else {}; G = {k: (g.lua(f'return tostring(rood.settings.get("{k}"))').get('results') or ['?'])[0] for k in ('lighting_preset', 'gi_method', 'msaa', 'aa', 'ao', 'shadows', 'haze', 'internal_resolution', 'interpolate', 'dynamic_lights', 'present_rate')}; print('  now:', G); None
            print(f'  {name:26} {(lambda S: ' '.join(f"{a} {b:.1f}" for a, b in sorted(S.items(), key=lambda x: -x[1])[:7]) + f" | sum {sum(S.values()):.1f} ms")(d.get("sections", {}))}  | processor {1000 * a / max(v, 1):.1f} ms per 1/60 s, {v} in 4 s | {" ".join(f"{x} {y:.1f}" for x, y in sorted(((x, y) for x, y in d.get("cpu_marks", {}).items() if x != "images" and isinstance(y, float)), key=lambda q: -q[1])[:4])} | clock,load {k}', flush=True)
except BaseException as x: print('STOPPED', type(x).__name__, x)
finally: P.finish(g)
