"""Which story event each room can start by itself: the trigger lists of all rooms, read from the game without graphics. usage (WSL): pc_triggers.py CARD PORT OUT.json [SECONDS]   carries on where OUT.json stops"""
import sys, pathlib, time, json, struct; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port, out = int(sys.argv[2]), pathlib.Path(sys.argv[3]); secs = float(sys.argv[4]) if len(sys.argv) > 4 else 600; T = time.time(); D = json.loads(out.read_text()) if out.exists() else {}; NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}
def begin():
    g = P.start(f'trig{port}', card=sys.argv[1], port=port, fast=True, env={'ROOD_RENDERER': 'null'}); g.sock.settimeout(40); g.wait_title(timeout=100); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); return g
def triggers(g):
    p = struct.unpack('<Q', bytes(g.read(NM['_mpdClearedSection'], 8)))[0]
    if not p: return []
    o = struct.unpack('<16H', bytes(g.read(p, 32))); r = []
    for a in o:
        if a == 0xffff: break
        b = bytes(g.read(p + a, 40)); r.append([b[0], b[1] | b[2] << 8, b[3:].hex()])
    return r
g = begin(); L = g.call('rooms'); L = L if isinstance(L, list) else L.get('rooms')
for x in L:
    k = f"{x['zone']}/{x['room']}"
    if k in D: continue
    if time.time() - T > secs: break
    try:
        g.call('room_goto', zone=x['zone'], room=x['room'], enemies=False, scripts=False); ok = False
        for _ in range(60):
            g.run(10); s = g.call('room_goto', action='status'); st = g.state()
            if s.get('phase') in (0, 4) and (st['zone'], st['room']) == (x['zone'], x['room']): ok = True; break
            if s.get('phase') == 0 and 'Arrived' not in (s.get('message') or ''): break
        D[k] = triggers(g) if ok else None
    except BaseException as e:
        print('STOPPED', k, type(e).__name__, str(e)[:80], flush=True); D[k] = None
        for q in g.processes: q.kill()
        g = begin()
    out.write_text(json.dumps(D))
print(len(D), 'of', len(L), 'rooms; not entered', sum(v is None for v in D.values()), f'{time.time() - T:.0f}s'); P.finish(g)
