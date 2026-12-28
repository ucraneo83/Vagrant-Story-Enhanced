"""Lists a room's event triggers and scripts from the disc. usage (WSL): play_script.py ZONE/ROOM [EVT numbers]   |  play_script.py --all OUT.json (the triggers of every room)"""
import sys, pathlib, json; R = pathlib.Path.home() / 'vs/pc/rood-boi'; sys.path[:0] = [str(R / 'pc/tools')]; import story_scan as S
lengths, evts, rooms = S.load(pathlib.Path.home() / 'vs/enh/data', str(R / 'disks/SLUS-01040.bin'))
N = {0x10: 'text', 0x40: 'ifflag', 0x41: 'ifflags', 0x42: 'jump', 0x50: 'setflag', 0x51: 'setflags', 0x54: 'wait', 0x68: 'ROOM', 0xF7: 'CHAIN', 0xF5: 'thread', 0xFF: 'end', 0xF6: 'endthread'}
def dis(code):
    p = 16; end = int.from_bytes(code[2:4], 'little') or len(code); end = min(end, len(code)); out = []
    while p < end:
        n = lengths[code[p]]
        if not n: out.append(f'{p:04x} ?? {code[p]:02x}'); break
        b = code[p:p + n]; x = ''
        if b[0] in (0x40, 0x50): x = f'flag {(b[2] >> 2) | (b[1] & 15) << 6} mode {b[1] & 0xf0:02x} value {S.s8(b[3])}' + (f' else {p + (b[4] | b[5] << 8):04x}' if b[0] == 0x40 else '')
        elif b[0] == 0x42: x = f'to {p + (b[1] | b[2] << 8):04x}'
        out.append(f'{p:04x} {N.get(b[0], "")} {b.hex()} {x}'); p += n
    return out
def story(x, t, depth=0, e=None):
    """The story steps an event (and what it chains to) can set."""
    e = t['event'] if e is None else e; c = S.door_script(x, e & 15) if e & 0x8000 else evts.get(e); r = set()
    for l in dis(c) if c else []:
        if 'setflag' in l and 'flag 130 ' in l: r.add(int(l.split('value')[1]))
        if ' CHAIN ' in l and depth < 5: b = bytes.fromhex(l.split()[2]); r |= set(story(x, t, depth + 1, b[1] | b[2] << 8))
    return sorted(r)
if sys.argv[1] == '--all':
    pathlib.Path(sys.argv[2]).write_text(json.dumps({f'{z}/{r}': dict(doors=len(x['doors']), triggers=[dict(type=t['type'], event=t['event'], conds=[list(c) for c in t['conds']], story=story(x, t)) for t in x['triggers']]) for (z, r), x in rooms.items()})); sys.exit()
z, r = map(int, sys.argv[1].split('/')); x = rooms[z, r]
for t in x['triggers']: print('trigger', t['type'], hex(t['event']), t['conds'])
if x['script']: print('ENTRY', len(x['script'])); print('\n'.join(dis(x['script'])[:120]))
for i in range(8):
    c = S.door_script(x, i) if x['doors'] and any(t['event'] == 0x8000 | i for t in x['triggers']) else None
    if c: print('SCRIPT', i); print('\n'.join(dis(c)[:60]))
for e in map(int, sys.argv[2:]): print('EVT', e); print('\n'.join(dis(evts[e])[:150]))
