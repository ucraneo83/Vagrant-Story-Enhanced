"""PC version, no graphics: into every room of the game, a moment of play in each. Reports rooms that stop the game. usage: pc_tour.py CARD PORT PART OF [VSYNCS]"""
import sys, pathlib, time, json; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
part, of = int(sys.argv[3]), int(sys.argv[4]); hold = int(sys.argv[5]) if len(sys.argv) > 5 else 90; T = time.time(); done, bad, skipped = 0, [], []
def begin():
    g = P.start(f'tour{sys.argv[2]}', card=sys.argv[1], port=int(sys.argv[2]), fast=True, env={'ROOD_RENDERER': 'null'}); g.sock.settimeout(40); g.wait_title(timeout=100); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); return g
g = begin(); r = g.call('rooms'); L = r if isinstance(r, list) else r.get('rooms') or r.get('list') or []; rooms = [(x.get('zone'), x.get('room')) for x in L]; mine = rooms[part::of]; print('rooms on the disc', len(rooms), 'in this part', len(mine), flush=True)
def enter(z, m):
    r = g.call('room_goto', zone=z, room=m, enemies=True, scripts=False)
    for _ in range(90):
        g.run(20); s = g.call('room_goto', action='status'); st = g.state()
        if s.get('phase') in (0, 4) and (st['zone'], st['room']) == (z, m): return st
        if s.get('phase') == 0 and 'Arrived' not in (s.get('message') or ''): return s.get('message')
    return s.get('message')
for z, m in mine:
    for attempt in (0, 1):
        try:
            r = enter(z, m)
            if not isinstance(r, dict):
                if attempt or 'waiting' not in (r or ''): skipped.append((z, m, r)); break
                P.finish(g); g = begin(); continue                       # something held the field: once more from a fresh start
            for d in ('up', 'left', 'down', 'right'): g.press(d, vsyncs=12, settle=hold // 4)
            done += 1; break
        except Exception as x:
            t = [l for l in P.log_tail(g, 6000).splitlines() if any(w in l for w in ('UNIMPL', 'crash', 'stack', 'refused'))][-3:]; bad.append((z, m)); print('STOPPED in', z, m, type(x).__name__, str(x)[:90], t, flush=True)
            for p in g.processes: p.kill()
            g = begin(); break
print(f'{time.time() - T:.0f}s visited {done}, stopped in {len(bad)}, not entered {len(skipped)}', skipped[:12]); P.finish(g); sys.exit(bool(bad))
