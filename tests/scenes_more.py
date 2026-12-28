"""Makes tests/scenes_more.json: the story scenes the port's list (story.json) leaves out, with the room, the place and the story flags they start with. The game's own test menus (event files 504 to 508) name most of them; the opening's come from the scripts.
usage: scenes_more.py   (reads the event scripts extracted under game/)"""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parents[1]; B = next((R / 'game').rglob('v1/events')); S = json.load(open(R / 'game/PC/pc/assets/cutscenes/story.json', encoding='utf-8'))['scenes']
D = {f.stem: (json.load(open(f, encoding='utf-8')).get('script') or {}).get('instructions') or [] for f in B.glob('*.json')}; known = {(s['zone'], s['room'], -1 if s['event'] == 4096 else s['event']) for s in S}; out = {}
wait = lambda n: sum(x.get('frames', 0) for x in D.get(n, ()) if x['op'] == 'wait_frames'); flag = lambda f: 130 if f.endswith('story-step') else int(f.split('.')[-1], 16)
def add(z, r, ev, cell, fl, src):
    n = f'evt-{ev:04}' if ev >= 0 else f'room-{z:03}-{r:02}'; talk = sum(x['op'] == 'show_dialog_text' for x in D.get(n, ())); frames = wait(n) + talk * 90
    if (z, r, ev) in known or n not in D or frames < 60: return
    out.setdefault(f'{z:03}-{r:02}' + (f'-e{ev:04}' if ev >= 0 else ''), dict(zone=z, room=r, event=ev, cell=cell, flags=fl, frames=frames, source=src))
for m in ('evt-0508', 'evt-0505', 'evt-0504', 'evt-0506', 'evt-0507'):
    fl, room, ev = {}, None, -1
    for x in D[m]:
        o = x['op']
        if 'flag' in o and 'branch' not in o and 'cache' not in o and x.get('flag') and isinstance(x.get('value', x.get('operand')), int) and flag(x['flag']) not in (16, 17): fl[flag(x['flag'])] = x.get('value', x.get('operand'))
        elif o == 'change_room': room = (int(x['zone'].split('.')[1], 16), x['room'], [x['tile_x'], x['surface'], x['tile_z'], x['facing']])
        elif o == 'load_next_event': ev = int(x['event'].split('.')[1], 16)
        elif o in ('jump_45', 'finish_event_ff'):
            if room: add(room[0], room[1], ev, room[2], {k: v for k, v in fl.items() if k > 1}, m)
            fl, room, ev = {}, None, -1
for z, r, ev, src in ((4, 0, -1, ''), (5, 0, -1, ''), (6, 0, -1, ''), (6, 0, 7, ''), (7, 0, -1, ''), (3, 0, 3, ''), (1, 1, -1, 'idle'), (2, 1, -1, 'idle'), (3, 1, -1, 'idle'), (4, 1, -1, 'idle'), (5, 1, -1, 'idle'), (5, 1, 14, 'idle'), (5, 1, 15, 'idle'), (20, 0, 20, ''), (19, 0, 26, ''), (19, 0, 56, ''), (12, 0, 81, ''), (19, 0, 82, ''), (49, 10, 86, ''), (51, 6, 48, '')): add(z, r, ev, None, {}, src or 'opening / chain')
for n in sorted(D):   # every other room whose own script moves the camera
    m = re.match(r'room-(\d+)-(\d+)$', n)
    if m and int(m[1]) and sum('camera' in x['op'] for x in D[n]) >= 12: add(int(m[1]), int(m[2]), -1, None, {}, 'room script')
out['005-00-chain'] = dict(zone=5, room=0, event=-1, cell=None, flags={}, frames=6400, source='the opening from here to its end: events 4, 5, 6 and 8 in room 8/0, each chained to the one before (alone they stay black)')
out['005-01-chain'] = dict(zone=5, room=1, event=-1, cell=None, flags={}, frames=3200, source='the second opening: events 14 and 15, each chained to the one before')
json.dump(out, open(R / 'tests/scenes_more.json', 'w', newline='\n'), indent=0); print(len(out), 'scenes,', sum(s['frames'] for s in out.values()), 'frames'); print(' '.join(f"{k}:{s['frames']}" for k, s in out.items()))
