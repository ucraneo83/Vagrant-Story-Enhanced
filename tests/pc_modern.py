"""Pictures of every tab of the modern menus, and of the title. usage: pc_modern.py CARD PORT [WINDOW] [KEY=VALUE;...]"""
import sys, pathlib, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
cfg = P.OUTDIR / f'modern{sys.argv[2]}.cfg'; cfg.write_text('internal_resolution 3\naa smaa\nlighting_preset original\nview_aspect auto\nui_menus 1\nui_upscale mmpx\nui_bubbles vector\nui_subpixel 1\n' + (sys.argv[4].replace('=', ' ').replace(';', '\n') + '\n' if len(sys.argv) > 4 else '')); g = P.start(f'modern{sys.argv[2]}', card=sys.argv[1], port=int(sys.argv[2]), wait=170, fast=True, window=sys.argv[3] if len(sys.argv) > 3 else '1280x800', env={'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': 'xbox', 'ROOD_GI': None, 'ROOD_SETTINGS': str(cfg)}); g.sock.settimeout(90)
def picture(n):
    g.pause(False); time.sleep(.8); g.pause()
    try: g.present_screenshot(str(g.out / f'{n}.ppm'), timeout=30)
    except Exception as x: None if (g.out / f'{n}.capture.ppm').exists() else print('no picture', n, x)
try:
    g.wait_title(timeout=170); g.pause(); picture('00title'); g.press('start', vsyncs=4, settle=90); picture('01files')
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); picture('02field'); g.press('triangle', vsyncs=3, settle=60); seen = []
    for k in range(9):
        m = g.call('ui_menu'); t = m.get('tab'); print(k, 'tab', t, 'rows', len(m.get('rows') or []) if isinstance(m.get('rows'), list) else m.get('rows'), flush=True)
        if t in seen: break
        seen.append(t); picture(f'1{k}_{t}'); g.press('r1', vsyncs=3, settle=40)
except Exception as x: print('STOPPED', type(x).__name__, x)
P.finish(g)
