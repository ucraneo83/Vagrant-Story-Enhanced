"""The balloon over a foe, kinds 1 to 7, a picture of each, as tests/scene_balloon.lua takes them on the emulated PlayStation: 1 to 3 dots in a round balloon, 4 a jagged one with "!".
usage (Windows, graphics): [VSE_EXE=... VSE_NM=...] pc_balloon.py PORT NAME [KEY=VALUE of a setting ...]"""
import sys, pathlib, json, struct, math; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port, name = int(sys.argv[1]), sys.argv[2]; more = [a.split('=') for a in sys.argv[3:]]; q = 'handheld'; O = P.OUTDIR / f'bal_{name}'; (O / 'pd/enhanced.look').mkdir(parents=True, exist_ok=True)
(O / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': 'remastered', 'quality': q})); (O / 's.cfg').write_text(''.join(l + '\n' for l in pathlib.Path(f'pc/defaults/{q}.cfg').read_text().splitlines() if l.split(' ')[0] not in dict(more)) + ''.join(f'{k} {v}\n' for k, v in more))
g = P.start(f'bal_{name}_run', card='game/PC-card-copy.mcd', port=port, fast=True, wait=170, window='1280x800', env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': 'xbox', 'ROOD_GI': None, 'SDL_VIDEO_DRIVER': 'offscreen'}); g.sock.settimeout(100)
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; rd = lambda a, n: bytes(g.read(a, n)); YAW = NM['vs_battle_cameraCurrentSpherical']; rec = lambda n: struct.unpack('<8i', rd(NM['pc_emote_record'], 32))['draw kind side x y z direction frame'.split().index(n)]
def pic(n):
    p = (O / f'{n}.ppm').resolve(); p.unlink(missing_ok=True); g.call('present_dump', path=str(p)); g.run(2); P.rood_rpc.wait_for_file(p, 20)
def tiles(p):                                                  # floor tiles as in pc_wide.py
    q = rd(NM['vs_battle_roomData'], 296); R, = struct.unpack('<Q', q[112:120]); w, h, o = struct.unpack('<3h', rd(R, 6)); n = w * h; col = rd(R, max(struct.unpack('<I', q[8:12])[0], 8 + 4 * n))
    def floor(x, z):
        c, = struct.unpack_from('<H', col, 8 + 2 * (z * w + x)); v = {col[8 + 4 * n + (c & 0x7ff) * 16 + j * 4 + i] for j in (1, 2) for i in (1, 2)}; v = v.pop() if len(v) == 1 else 0x80; H = (v + ((c & 0xf800) >> 9)) & 0x7f; return None if v & 0x80 or H == 0x7f else (o - 2 * H) * 8
    return sorted((math.hypot(x * 128 + 64 - p['x'], z * 128 + 64 - p['z']), x * 128 + 64, floor(x, z), z * 128 + 64) for z in range(h) for x in range(w) if floor(x, z) is not None and abs(floor(x, z) - p['y']) < 200)
def stand(foe, at, yaw, times=2):
    for _ in range(times):
        g.write(int.from_bytes(rd(NM['vs_actors_actorRecords'] + 8 * foe, 8), 'little') + 0x1C, struct.pack('<3h', *map(int, at)))   # (as play_lib.place: the Windows build has no table of names)
        g.write(YAW, struct.pack('<i', yaw)); g.write(NM['vs_battle_actorMarkers'] + foe, b'\x04'); g.run(3)
def label(e):
    n = struct.unpack('<h', rd(NM['vs_battle_floatingLabelCount'], 2))[0]; base = int.from_bytes(rd(NM['vs_battle_floatingLabels'], 8), 'little'); g.write(base + 24 * n, e); g.write(NM['vs_battle_floatingLabelCount'], struct.pack('<h', n + 1))
try:
    g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(500); g.write(NM['pc_enh_god'], struct.pack('<i', 1))
    g.call('room_goto', zone=9, room=3, enemies=True, cell=[2, 0, 14, 0]); g.run(700); st = g.state(); foe = next(a['slot'] for a in st['actors'] if a['slot'])
    p = st['player']; A = NM['vs_battle_actorMarkers'] + foe
    for k in (1, 2, 3, 4, 5, 6, 7):
        stand(foe, (p['x'] - 100, p['y'], p['z'] - 60), 3072, 2)
        for _ in range(6): g.write(A, bytes([k])); g.run(1)
        f = (O / f'k{k}.ppm').resolve(); f.unlink(missing_ok=True); g.write(A, bytes([k])); g.call('present_dump', path=str(f)); g.run(1); g.write(A, bytes([k])); g.run(1); print('kind', k, 'drawn', rec('draw'), rec('kind'), 'side', rec('side'), 'at', rec('x'), rec('y'), 'marker now', rd(A, 1)[0]); P.rood_rpc.wait_for_file(f, 20)
    print('done')
except Exception as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 600))
P.finish(g)
