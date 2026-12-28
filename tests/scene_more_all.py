"""All sheets of scene_more_sheet.py and a list, the least alike first. usage (WSL): scene_more_all.py REF PCDIR OUTDIR"""
import sys, pathlib, subprocess, re
from concurrent.futures import ThreadPoolExecutor as TP
ref, pc, out = pathlib.Path(sys.argv[1]).expanduser(), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True); H = pathlib.Path(__file__).resolve().parent
L = [d.name for d in sorted(ref.iterdir()) if (pc / d.name).is_dir()]
def one(k): return subprocess.run(['python3', str(H / 'scene_more_sheet.py'), str(ref), str(pc), str(out / f'{k}.png'), k], capture_output=True, text=True).stdout.strip()
with TP(2) as t: R = list(t.map(one, L))
R.sort(key=lambda r: -float((re.search(r'mean ([\d.]+)', r) or [0, '999'])[1])); (out / 'list.txt').write_text('\n'.join(R)); print('\n'.join(R))
