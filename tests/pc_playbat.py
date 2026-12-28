"""Starts play.bat as a double-click does (its own settings folder), looks, quits cleanly; settings and saves must stay as they are. usage: pc_playbat.py"""
import os, sys, subprocess, time, pathlib, hashlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P; import rood_rpc
R = P.ROOT; watch = [R / 'pc/user/settings.cfg', R / 'pc/user/plugin_data/enhanced.look/settings.json']; h = lambda: [hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None for p in watch]; a = h(); saves = sorted(str(p) for p in (R / 'pc/save').rglob('*'))
p = subprocess.Popen(['cmd.exe', '/c', '.\\play.bat'], cwd=R, env=dict(os.environ, ROOD_RPC='tcp:48701:abcdef0123456789abcdef0123456789'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); t = time.time(); path = 'tcp:48701:abcdef0123456789abcdef0123456789'
while not rood_rpc.listening(path) and time.time() - t < 90: time.sleep(.3)
g = rood_rpc.Game(path, []); g.sock.settimeout(60); print(f'started in {time.time() - t:.0f}s'); time.sleep(12); s = g.status(); time.sleep(3); u = g.status(); print('running', u['vsync'] > s['vsync'], 'look', g.lua('return rood.settings.get("plugin:enhanced.look/look")', plugin='enhanced.look').get('results'), 'window', g.call('system').get('window'))
try: g.call('quit')
except Exception: pass
print('play.bat ended with', p.wait(30)); print('settings unchanged', h() == a, '; new save files', [x for x in sorted(str(q) for q in (R / 'pc/save').rglob('*')) if x not in saves]); print([l for l in (R / 'rood.log').read_text(errors='replace').splitlines() if 'rror' in l or 'crash' in l][:5])
