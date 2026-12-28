"""Prints the settings scene_warp.lua needs for a story scene. usage (WSL): eval "$(scene_env.py ID)\""""
import json, os, sys
s = next(s for s in json.load(open(os.path.expanduser('~/vs/pc/rood-boi/pc/assets/cutscenes/story.json')))['scenes'] if s['id'] == sys.argv[1])
print(f"export VS_DEST={s['zone']}:{s['room']} VS_STORY='{' '.join(f'{k}={v}' for k, v in s['flags'].items()) or '170=0'}'" + (f" VS_EVENT={s['force']}" if s['start'] == 'trigger' else ''))
