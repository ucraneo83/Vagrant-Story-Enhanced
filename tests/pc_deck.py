"""The Steam Deck folder as it is handed out: its own program, settings and look, 1280x800, on Linux with a software Vulkan driver. usage (WSL): pc_deck.py FOLDER CARD PORT"""
import os, sys, pathlib, time, shutil; D = pathlib.Path(sys.argv[1]).resolve(); os.environ['VSE_PC'] = str(D); os.environ['VSE_EXE'] = 'rood'; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
T = time.time(); say = lambda *a: print(f'{time.time() - T:4.0f}s', *a, flush=True); O = P.OUTDIR / 'deckrun'; shutil.rmtree(O, ignore_errors=True); O.mkdir(parents=True); shutil.copy(D / 'pc/first/settings.cfg', O / 'settings.cfg'); shutil.copytree(D / 'pc/first/plugin_data', O / 'plugin_data')
g = P.start('deck', card=sys.argv[2], port=int(sys.argv[3]), fast=True, wait=100, window='1280x800', env={'ROOD_SETTINGS': str(O / 'settings.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'plugin_data'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None, 'VK_ICD_FILENAMES': '/usr/share/vulkan/icd.d/lvp_icd.json', 'VK_DRIVER_FILES': '/usr/share/vulkan/icd.d/lvp_icd.json'}); g.sock.settimeout(120)
def picture(n):
    try: g.present_screenshot(str(g.out / f'{n}.ppm'), timeout=60)
    except Exception as x: None if (g.out / f'{n}.capture.ppm').exists() else say('no picture', n, str(x)[:100])
try:
    g.wait_title(timeout=300); g.pause(); say('title'); picture('0title'); r = g.lua('return rood.settings.get("plugin:enhanced.look/look") .. " " .. rood.settings.get("plugin:enhanced.look/quality") .. " " .. rood.settings.get("renderer")', plugin='enhanced.look'); say('look', r.get('results') or r.get('output'))
    g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(300); say('in room', g.state()['zone'], g.state()['room']); picture('1field'); g.press('triangle', vsyncs=3, settle=60); picture('2menu')
except Exception as x: say('STOPPED', type(x).__name__, x)
t = P.log_tail(g, 200000).splitlines(); print([l for l in t if any(w in l for w in ('[vk]', 'crash', 'rror'))][:12]); P.finish(g)
