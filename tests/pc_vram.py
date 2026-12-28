"""Graphics memory while the quality is changed again and again: it must not grow, and the game must not stop. usage: pc_vram.py CARD PORT [ROUNDS] [KEY=VALUE,KEY=VALUE|...]"""
import sys, pathlib, time, subprocess; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
cfg = P.OUTDIR / f'vram{sys.argv[2]}.cfg'; cfg.write_text('internal_resolution 1\naa off\nlighting_preset original\n'); g = P.start(f'vram{sys.argv[2]}', card=sys.argv[1], port=int(sys.argv[2]), wait=170, fast=True, window='1920x1080', env={'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None, 'ROOD_SETTINGS': str(cfg)}); g.sock.settimeout(90)
mem = lambda: int(subprocess.run(['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout)
def set_(lines):
    for l in lines.split(','): k, v = l.split('='); r = g.lua(f'rood.settings.set("{k}", {v if v in ("true", "false") or v[0].isdigit() and v.isdigit() else chr(34) + v + chr(34)})'); assert r['ok'], r
combos = sys.argv[4].split('|') if len(sys.argv) > 4 else ['internal_resolution=1,msaa=off,lighting_preset=original', 'internal_resolution=2,msaa=off,lighting_preset=low', 'internal_resolution=3,msaa=off,lighting_preset=medium', 'internal_resolution=4,msaa=4x,lighting_preset=high']
try:
    g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); print('start', mem(), 'MB', flush=True)
    for r in range(int(sys.argv[3]) if len(sys.argv) > 3 else 3):
        row = []
        for c in combos: set_(c); g.pause(False); time.sleep(2.5); g.pause(); row.append(mem())
        print('round', r + 1, 'MB', row, flush=True)
    print('no stop')
except Exception as x: print('STOPPED', type(x).__name__, x)
print([l for l in P.log_tail(g, 100000).splitlines() if 'failed' in l or 'cannot make' in l][:6]); P.finish(g)
