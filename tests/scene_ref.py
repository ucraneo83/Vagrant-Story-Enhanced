"""The story scenes that start on entering a room, filmed on the emulated PlayStation (the original disc), as the reference for the PC version's pictures.
SR_START=trigger: those a trigger starts (scene_warp.lua VS_EVENT); SR_END: frames to film.
usage (WSL): scene_ref.py OUT STEP JOBS [ID ...]   pictures: OUT/ID/n00000.png, n = frames since the zone came up"""
import sys, os, time, shutil, json, subprocess, pathlib, concurrent.futures as F
import numpy as np
from PIL import Image
P = pathlib.Path(__file__).resolve().parents[1]; H = pathlib.Path.home(); O = pathlib.Path(sys.argv[1]); step = int(sys.argv[2]); want = sys.argv[4:]
S = [s for s in json.load(open(H / 'vs/pc/rood-boi/pc/assets/cutscenes/story.json'))['scenes'] if s['start'] in os.environ.get('SR_START', 'entry') and not s['skip'] and (not want or s['id'] in want)]
LEN = json.load(open(os.environ['SR_LENGTHS'])) if os.environ.get('SR_LENGTHS') else {}  # {ID: frames to film}
def one(s):
    n = 'ref_' + s['id']; end = LEN.get(s['id']) or int(os.environ.get('SR_END') or s['frames'] + 900)
    e = dict(os.environ, VS_DEST=f"{s['zone']}:{s['room']}", VS_STORY=' '.join(f'{k}={v}' for k, v in s['flags'].items()) or '170=0', VS_WANT=f'1-{end}/{step}', VS_END=str(end), VS_FRAMES='60000', LIMIT=os.environ.get('SR_LIMIT', '240')); e.update({'VS_EVENT': str(s['force'])} if s['start'] == 'trigger' else {})
    run = H / 'vs/runs' / n; r = None
    for _ in range(4):  # (the emulator freezes at times on a busy computer: no new picture for a minute, then once more)
        shutil.rmtree(run, ignore_errors=True); q = subprocess.Popen(['bash', str(P / 'tests/play.sh'), n, str(H / 'vs/states/start.sst'), str(P / 'tests/scene_warp.lua')], env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True); last = (0, time.time())
        while q.poll() is None:
            time.sleep(2); k = len(os.listdir(run)) if run.exists() else 0; last = (k, time.time()) if k != last[0] else last
            if time.time() - last[1] > 60: os.killpg(q.pid, 9); subprocess.run(['pkill', '-9', '-f', f'runs/{n}/home']); break  # (the emulator is in a group of its own)
        r = q.communicate()[0]
        if q.returncode == 0: break
    d = O / s['id']; d.mkdir(parents=True, exist_ok=True); [f.unlink() for f in d.glob('*.png')]; tags = {}
    for l in open(run / 'log.txt', errors='replace'):
        if l.startswith('@') and ' shot ' in l and l.split('_')[-1].strip().isdigit() and '_' in l: tags[int(l[1:].split()[0])] = int(l.split('_')[-1])
    k = 0
    for f in sorted(run.glob('f*.raw')):
        a, wh, bpp = f.stem.split('_'); w, h = map(int, wh.split('x')); fr = int(a[1:])
        if fr not in tags: continue
        raw = f.read_bytes(); w = max(w, 1); h = max(h, 1)
        if len(raw) >= w * h * 3: im = Image.frombytes('RGB', (w, h), raw[:w * h * 3])
        else: v = np.frombuffer(raw, '<u2', w * h).reshape(h, w).astype(int); im = Image.fromarray(np.stack([(v >> q & 31) * 255 // 31 for q in (0, 5, 10)], -1).astype('u1'), 'RGB')
        im.save(d / f'n{tags[fr]:05}.png'); f.unlink(); k += 1
    (P / f'tests/shots_{n}.png').unlink(missing_ok=True); return s['id'], k, [l for l in r.splitlines() if 'zone' in l or 'exit' in l or 'event' in l or 'trigger' in l]
with F.ThreadPoolExecutor(int(sys.argv[3])) as x:
    for r in F.as_completed([x.submit(one, s) for s in S]): print(*r.result(), flush=True)
