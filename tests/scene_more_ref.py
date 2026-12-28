"""The scenes of scenes_more.json on the emulated PlayStation (the original disc), one after another; carries on where it stopped. usage (WSL): scene_more_ref.py OUT STEP MAXFRAMES SECONDS [ID ...]   pictures OUT/ID/n00000.png, OUT/ID/log.txt"""
import sys, os, json, time, shutil, subprocess, pathlib, numpy as np
from PIL import Image
P = pathlib.Path(__file__).resolve().parents[1]; H = pathlib.Path.home(); O = pathlib.Path(sys.argv[1]).expanduser(); step, most, secs = int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]); want = sys.argv[5:]; T = time.time(); L = json.load(open(P / 'tests/scenes_more.json'))
for k, s in L.items():
    d = O / k
    if (want and k not in want) or (not want and (d / 'log.txt').exists()): continue
    if time.time() - T > secs: print('time over at', k); break
    end = min(most, int(s['frames'] * 1.5) + (500 if not os.environ.get('VS_LONG') else 7600)); n = 'more_' + k; run = H / 'vs/runs' / n
    e = dict(os.environ, VS_DEST=f"{s['zone']}:{s['room']}", VS_STORY=' '.join(f'{a}={b}' for a, b in s['flags'].items()) or '170=0', VS_WANT=f'1-{end}/{step}', VS_END=str(end), VS_STOP='200', VS_LATE='1', VS_FRAMES='60000', LIMIT='200'); e.update({'VS_FIRST': '1'} if os.environ.get('VS_FIRST') else {}); e.update({'VS_EVENT': str(s['event'])} if s['event'] >= 0 else {})
    for _ in range(2):   # (the emulator freezes at times: no new picture for a minute, then once more)
        shutil.rmtree(run, ignore_errors=True); q = subprocess.Popen(['nice', '-n', '10', 'bash', str(P / 'tests/play.sh'), n, str(H / 'vs/states/start.sst'), str(P / 'tests/scene_warp.lua')], env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True); last = (0, time.time())
        while q.poll() is None:
            time.sleep(1); c = len(os.listdir(run)) if run.exists() else 0; last = (c, time.time()) if c != last[0] else last
            if time.time() - last[1] > 60: os.killpg(q.pid, 9); subprocess.run(['pkill', '-9', '-f', f'runs/{n}/home']); break
        r = q.communicate()[0]
        if q.returncode == 0: break
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); tags = {}; c = 0
    for l in open(run / 'log.txt', errors='replace'):
        if l.startswith('@') and ' shot ' in l and l.split('_')[-1].strip().isdigit(): tags[int(l[1:].split()[0])] = int(l.split('_')[-1])
    for f in sorted(run.glob('f*.raw')):
        a, wh, b = f.stem.split('_'); w, h = map(int, wh.split('x')); raw = f.read_bytes()
        if int(a[1:]) in tags and w and h:
            if len(raw) >= w * h * 3: im = Image.frombytes('RGB', (w, h), raw[:w * h * 3])
            else: v = np.frombuffer(raw, '<u2', w * h).reshape(h, w).astype(int); im = Image.fromarray(np.stack([(v >> x & 31) * 255 // 31 for x in (0, 5, 10)], -1).astype('u1'), 'RGB')
            im.save(d / f'n{tags[int(a[1:])]:05}.png'); c += 1
        f.unlink()
    (P / f'tests/shots_{n}.png').unlink(missing_ok=True); m = [x for x in r.splitlines() if any(w in x for w in ('zone', 'event', 'trigger', 'over', 'ERROR', 'exit'))]; (d / 'log.txt').write_text('\n'.join(m)); shutil.rmtree(run, ignore_errors=True); print(f'{time.time() - T:.0f}s', k, c, 'pictures', m[-2:], flush=True)
