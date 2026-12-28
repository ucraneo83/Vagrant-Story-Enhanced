"""Runs code on a save state with the picture on. usage: play_shot.py SNAPSHOT OUTDIR 'code with s and shot(name)'"""
import sys, pathlib; import play_lib as L
out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); s = L.Play('shot', port=47744, snapshot=sys.argv[1], env={'ROOD_RENDERER': 'vulkan', 'ROOD_SCALE': '2'})
def shot(n):
    f = out / f'{n}.png'
    try: s.g.present_screenshot(str(f), timeout=40)
    except Exception as x:
        try: s.g.screenshot(str(f))
        except Exception as y: print('no picture', n, str(x)[:200], str(y)[:200])
try: exec(sys.argv[3])
finally: L.P.finish(s.g)
