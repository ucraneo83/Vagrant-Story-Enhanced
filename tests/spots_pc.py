"""Ashley set down on every floor tile of a room, seen from four sides: is he hidden by something the PlayStation leaves out? Writes SPOTS.txt for tests/scene_spots.lua, which does the same on the emulated PlayStation; tests/spots_sheet.py lays both side by side.
usage (Windows): [ROOM=ZONE/ROOM] [DOORS=1] [YAWS=0,1024,...] spots_pc.py STATE OUT_DIR [EVERY]"""
import sys, os, pathlib, struct; os.environ.setdefault('LOOK', 'handheld'); os.environ['PICS'] = '0'; import play_lib as L
out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); every = int(sys.argv[3]) if len(sys.argv) > 3 else 1; s = L.Play('spots', port=47790, snapshot=sys.argv[1]); YAW = L.NM['vs_battle_cameraCurrentSpherical']
try:
    if os.environ.get('ROOM'):                                 # ROOM=ZONE/ROOM: from any state, into that room
        z, r = map(int, os.environ['ROOM'].split('/')); g = s.geo(); s.g.call('room_goto', zone=z, room=r, enemies=True)
        for _ in range(200):
            s.g.run(6)
            if s.where() == os.environ['ROOM'] and s.pos(): break
        s.g.run(60)
    s.advance(); g = s.geo(); k = s.where(); S = []
    for z in range(g['h']):
        for x in range(g['w']):
            q = [g['fl'][(z * 4 + j) * g['W'] + x * 4 + i] for j in (1, 2) for i in (1, 2)]
            if None not in q and max(q) - min(q) < 8 and -1500 < q[0] < 400: S.append((x * 128 + 64, min(q) - 2, z * 128 + 64))
    if os.environ.get('DOORS'): D = s.doors(k); S = [q for q in S if any(abs(q[0] // 128 - d['x']) + abs(q[2] // 128 - d['z']) <= 1 for d in D)]   # DOORS=1: only on and beside the doorways
    S = S[::every]; (out / 'spots.txt').write_text(' '.join(','.join(map(str, p)) for p in S)); print(k, len(S), 'spots', flush=True); s.g.call('snapshot', action='mark')
    for n, p in enumerate(S):
        for a, v in zip('xyz', p): s.place(a, v)
        for yaw in map(int, os.environ.get('YAWS', '512,1536,2560,3584').split(',')):
            for _ in range(3): s.g.write(YAW, struct.pack('<i', yaw)); s.g.run(6)
            q = s.st(); f = (out / f'{n:03}_{yaw:04}.ppm').resolve(); s.g.call('present_dump', path=str(f)); s.g.run(3); L.P.rood_rpc.wait_for_file(f, 20); L.pack(f)
            if q['zone'] is None or s.where() != k: print('left the room at', p); raise SystemExit
        if n % 10 == 0: print(n, p, s.pos(), 'yaw', s.i('vs_battle_cameraCurrentSpherical') & 4095, flush=True)
finally: L.P.finish(s.g)
