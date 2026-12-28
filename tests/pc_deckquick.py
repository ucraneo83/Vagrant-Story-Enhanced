"""Quick check of the Steam Deck folder on this computer: null = the game without graphics (title, saved game, room, menu), else a small picture drawn by a software Vulkan driver.
usage (WSL): pc_deckquick.py FOLDER CARD PORT null|WIDTHxHEIGHT"""
import os, sys, pathlib, time, shutil; D = pathlib.Path(sys.argv[1]).resolve(); os.environ['VSE_PC'] = str(D); os.environ['VSE_EXE'] = 'rood'; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
null = sys.argv[4] == 'null'; T = time.time(); say = lambda *a: print(f'{time.time() - T:4.0f}s', 'null' if null else 'vulkan', *a, flush=True); O = P.OUTDIR / f'dq{sys.argv[3]}'; shutil.rmtree(O, ignore_errors=True); O.mkdir(parents=True); shutil.copy(D / 'pc/first/settings.cfg', O / 'settings.cfg'); shutil.copytree(D / 'pc/first/plugin_data', O / 'plugin_data')
lvp = {'VK_ICD_FILENAMES': '/usr/share/vulkan/icd.d/lvp_icd.json', 'VK_DRIVER_FILES': '/usr/share/vulkan/icd.d/lvp_icd.json', 'ROOD_SCALE': '1'}
g = P.start(f'deckq{sys.argv[3]}', card=sys.argv[2], port=int(sys.argv[3]), fast=True, wait=100, window='320x240' if null else sys.argv[4], env={'ROOD_SETTINGS': str(O / 'settings.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'plugin_data'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None} | ({'ROOD_RENDERER': 'null'} if null else lvp)); g.sock.settimeout(200)
try:
    g.wait_title(timeout=230); g.pause(); say('title'); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(300); s = g.state(); say('in room', s['zone'], s['room'])
    if not null: p = O / 'room.ppm'; g.call('present_dump', path=str(p)); g.run(3); say('picture', P.rood_rpc.wait_for_file(p, 60), p)
    g.press('triangle', vsyncs=3, settle=60); say('menu', (g.call('ui_menu') or {}).get('tab')); print('OK')
except Exception as x: say('STOPPED', type(x).__name__, x, P.log_tail(g, 600))
P.finish(g)
