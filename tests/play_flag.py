"""Which events set or test a story flag. usage (WSL): play_flag.py NUMBER [set]"""
import sys, json, pathlib; D = sorted((pathlib.Path.home() / 'vs/pc/tests/content').glob('*/v1/events'))[0]; n = int(sys.argv[1]); k = '"vs/flag.story-step"' if n == 130 else f'"vs/flag.{hex(n)}"'
for f in sorted(D.glob('*.json')):
    t = f.read_text()
    if k not in t: continue
    for i in json.loads(t)['script']['instructions']:
        if i.get('flag') == k[1:-1] and ('apply' in i['op'] or len(sys.argv) < 3): print(f.stem, i['id'], i['op'][:30], i.get('operation') or i.get('test'), i.get('operand', i.get('immediate')))
