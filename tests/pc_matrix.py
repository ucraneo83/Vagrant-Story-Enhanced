"""Speed without a limit for setting combinations in room 9/3 at 1920x1080. usage: pc_matrix.py CARD PORT name:key=value,key=value ..."""
import sys, pathlib, time, subprocess; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
cfg = P.OUTDIR / f'matrix{sys.argv[2]}.cfg'; cfg.write_text('internal_resolution 1\naa smaa\nlighting_preset original\nview_aspect auto\nui_menus 1\nui_upscale mmpx\nui_bubbles vector\nui_subpixel 1\ndust 1\n'); g = P.start(f'matrix{sys.argv[2]}', card=sys.argv[1], port=int(sys.argv[2]), wait=170, fast=True, window='1920x1080', env={'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None, 'ROOD_SETTINGS': str(cfg)}); g.sock.settimeout(90)
mem = lambda: int(subprocess.run(['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout)
def picture(n):
    try: g.present_screenshot(str(g.out / f'{n}.ppm'), timeout=30)
    except Exception: pass
try:
    g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); g.call('room_goto', zone=9, room=3, enemies=True, cell=[2, 0, 14, 0]); g.run(600)
    for c in sys.argv[3:]:
        name, _, lines = c.partition(':')
        for l in filter(None, lines.split(',')):
            k, v = l.split('='); r = g.lua(f'rood.settings.set("{k}", {v if v in ("true", "false") or v.isdigit() else chr(34) + v + chr(34)})'); None if r['ok'] else print(k, v, r.get('output'))
        g.pause(False); time.sleep(2); a, t = g.status(), time.time(); time.sleep(3); b, u = g.status(), time.time(); print(f'{name:28} {100 * (b["vsync"] - a["vsync"]) / (u - t) / 59.94:4.0f}%  {mem()} MB', flush=True); picture(name); g.pause()
except Exception as x: print('STOPPED', type(x).__name__, x)
P.finish(g)
