"""Before and after pictures of documentation/43 on the real graphics card: a foe near the edge of the wide picture (16:10) with a damage number and a status word, and rain in the outer parts.
The place is looked for once (FIND, with the corrected program: it knows how far out he can be seen) and kept in PLACE.json, so that both programs show the same. The label is put into the game's own list, as the game does it.
usage (Windows, graphics): [VSE_EXE=... VSE_NM=...] pc_widepics.py PORT NAME PLACE.json [find]"""
import sys, pathlib, json, struct, math; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port, name, place = int(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]); find = 'find' in sys.argv[4:]; q = 'handheld'; O = P.OUTDIR / f'wp_{name}'; (O / 'pd/enhanced.look').mkdir(parents=True, exist_ok=True)
(O / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': 'remastered', 'quality': q})); (O / 's.cfg').write_text(pathlib.Path(f'pc/defaults/{q}.cfg').read_text())
g = P.start(f'wp_{name}_run', card='game/PC-card-copy.mcd', port=port, fast=True, wait=170, window='1280x800', env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': 'xbox', 'ROOD_GI': None, 'SDL_VIDEO_DRIVER': 'offscreen'}); g.sock.settimeout(100)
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
    for zone, room in ((50, 5), (28, 11)):
        r = g.call('room_goto', zone=zone, room=room, enemies=False, scripts=True)
        for _ in range(30):
            g.run(30)
            if g.state().get('zone') == zone: g.run(300); break
        g.call('weather', kind=1); g.run(240); print('room', g.state().get('zone'), g.state().get('room'), 'weather', rd(NM['vs_field_roomWeatherKind'], 1)[0])
        for k in range(4): pic(f'3_rain_{zone}_{k}'); g.run(20)
    g.call('room_goto', zone=9, room=3, enemies=True, cell=[2, 0, 14, 0]); g.run(700); st = g.state(); foe = next(a['slot'] for a in st['actors'] if a['slot'])
    if find:
        out = []
        for r, *at in [t for t in tiles(st['player']) if 170 < t[0] < 420]:
            for k in range(0, 4096, 128):
                stand(foe, at, k)
                if rec('draw') == 1 and 322 <= rec('x') <= 336 and 60 < rec('y') < 150: out.append((abs(rec('x') - 330), at, k, rec('x'), rec('y')))
            if len(out) > 4: break
        if not out: raise SystemExit('no place found')
        b = min(out); print('places', len(out), 'taken', b); place.write_text(json.dumps({'at': b[1], 'yaw': b[2]}))
    p = st['player']; stand(foe, (p['x'] - 100, p['y'], p['z'] - 60), 3072, 4); print('in the middle: marker', rec('draw'), rec('x'), rec('y')); pic('0_middle')   # (the same balloon in the middle, to compare)
    w = json.loads(place.read_text()); stand(foe, w['at'], w['yaw'], 4); print('foe', foe, w, 'marker', rec('draw'), rec('x'), rec('y')); pic('1_marker')
    label(struct.pack('<4hBBBBHBB2h4s', 0, -40, 0, 0, 1, foe, 255, 0, 0x8000 | 123, 0, 3, 4096, 4096, b'123\0'))
    label(struct.pack('<4hBBBBHBB2h4s', 0, 0, 0, 0, 2, foe, 0xFB, 0, 3, 0, 0, 0, 0, b'\0' * 4))
    for k in range(5): stand(foe, w['at'], w['yaw'], 2); pic(f'2_label_{k}')
    print('done')
except Exception as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 600))
P.finish(g)
