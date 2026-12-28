"""Drives the Windows PC version by its own remote control (rood_rpc.py of the port). Scratch saves only; the player's folder is never used.
usage: import pc_game; g = pc_game.start('name', card=COPY_OF_A_CARD)"""
import os, sys, pathlib, secrets, subprocess, time, shutil
LINUX = sys.platform != 'win32'
ROOT = pathlib.Path(os.environ.get('VSE_PC') or (pathlib.Path.home() / 'vs/pc/rood-boi' if LINUX else pathlib.Path(__file__).resolve().parents[1] / 'game' / 'PC')); OUTDIR = pathlib.Path.home() / 'vs/pc/tests' if LINUX else ROOT.parent / 'PC-tests'
BINARY = ROOT / (os.environ.get('VSE_EXE') or ('pc/build/boot64/rood_battle_probe' if LINUX else 'rood.exe')); NM = pathlib.Path(os.environ.get("VSE_NM") or OUTDIR / "nm.txt")
os.environ['ROOD_OUT'] = str(OUTDIR); os.environ['ROOD_BINARY'] = str(BINARY); os.environ['PYTHONDONTWRITEBYTECODE'] = '1'; sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / 'pc/tools'), str(pathlib.Path.home() / 'vs/pc/rood-boi/pc/tools')]
import rood_rpc
from rood_rpc import Game, RpcError
def _tie(p):
    """The game closes when this script ends, however it ends (a Windows job that kills its programs when its last handle goes)."""
    import ctypes as c
    k = c.WinDLL('kernel32', use_last_error=True); k.CreateJobObjectW.restype = c.c_void_p; info = (c.c_byte * 144)(); c.c_uint32.from_buffer(info, 16).value = 0x2000
    job = k.CreateJobObjectW(None, None); ok = k.SetInformationJobObject(c.c_void_p(job), 9, info, 144) and k.AssignProcessToJobObject(c.c_void_p(job), c.c_void_p(int(p._handle)))
    if not ok: print('warning: the game is not tied to this script', c.get_last_error())
def start(name, card=None, port=47411, preset='original', fast=False, window='960x720', env=None, movies=False, wait=90):
    out = OUTDIR / name; shutil.rmtree(out, ignore_errors=True); out = OUTDIR / f'{name}_{int(time.time())}' if out.exists() else out; out.mkdir(parents=True); token = secrets.token_hex(16)
    e = dict(os.environ, ROOD_RPC=f'tcp:{port}:{token}', ROOD_AUDIO='none', ROOD_CONTROLLER='none', ROOD_RENDERER='vulkan', ROOD_LIGHTING_PRESET=preset, ROOD_GI='0', ROOD_SETTINGS=str(out / 'settings.cfg'),
             ROOD_SAVE_DIR=str(out / 'saves'), ROOD_CARD1=str(out / 'card1.mcd'), ROOD_CARD2=str(out / 'none.mcd'), ROOD_CONTENT=str(OUTDIR / 'content'), ROOD_PLUGIN_DATA=str(out / 'plugin_data'), ROOD_WINDOW=window, ROOD_WINDOW_NOFOCUS='1', ROOD_BUTTON_PROMPTS='original', ROOD_OUT=str(out))
    if card: shutil.copy(card, out / 'card1.mcd')
    e.update(env or {}); e = {k: v for k, v in e.items() if v is not None}; log = open(out / 'game.log', 'w')
    p = subprocess.Popen([str(BINARY)] + ([] if LINUX and (env or {}).get('ROOD_RENDERER') == 'null' else ['--window']) + ([] if movies else ['--skip-movies']) + (['--fast'] if fast else []), cwd=ROOT, env=e, stdout=log, stderr=subprocess.STDOUT); None if LINUX else _tie(p); t = time.time()
    path = f'tcp:{port}:{token}'
    while not rood_rpc.listening(path):
        if p.poll() is not None or time.time() - t > wait: p.kill(); raise SystemExit(f'game did not start (status {p.poll()}): ' + (out / 'game.log').read_text(errors='replace')[-3000:])
        time.sleep(.1)
    g = Game(path, [p]); g.log = str(out / 'game.log'); g.out = out; g.started = time.time() - t; return g
def shot(g, name):
    f = g.out / f'{name}.png'
    try: g.screenshot(str(f))
    except Exception as x: print('no picture', name, x); return None
    return f
def log_tail(g, n=1500): return pathlib.Path(g.log).read_text(errors='replace')[-n:]
def finish(g):
    """Asks the game to quit; killing it while it draws can leave a dead process stuck in the graphics driver."""
    try: g.call('quit')
    except Exception: pass
    for p in g.processes:
        try: p.wait(15)
        except Exception: p.kill()
