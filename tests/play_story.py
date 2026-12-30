"""Plays the story in order: from room to room by the doors, fights, events; stops at the first thing it cannot do. usage (WSL): play_story.py NAME [SNAPSHOT] [SECONDS] [LAST_GOAL_INDEX]
   or play_story.py NAME SNAPSHOT SECONDS explore : from there into every room not visited yet (visited.json), with its foes, chest and events"""
import sys, time, math, heapq, json, pathlib; import play_lib as L
# (room, story step (flag 130) reached there, area number (flag 187: the game counts its areas 1-38 in story order; bosses appear only in their time)); None: not asked for
def V(*r): return [(x, None, None) for x in r]
ROUTE = [('9/0', 1, None), ('9/4', 2, None), ('9/5', 3, None), ('9/6', 4, None), ('9/8', 5, None), ('9/13', 6, 1), ('9/11', 7, None), ('9/12', 8, None), ('9/1', 11, None), ('9/2', 12, None), ('11/0', 12, 3), ('13/0', 12, 4), ('13/4', (191, 2), None), ('13/6', 12, 5), ('14/0', 12, 6),
         ('13/12', 20, 6), ('15/0', 21, 6), ('16/0', 21, 7), ('17/0', 21, 8), ('32/0', 31, 9), ('32/3', 33, 9), ('28/0', 33, 10), ('28/2', 34, 10), ('50/0', 34, 11), ('50/6', 34, 12), ('50/17', 34, 13), ('50/10', (909, 1), None), ('50/20', 34, 14), ('50/22', 36, 16), ('32/5', 36, 17),
         *V('32/4'), ('32/7', 37, 17), ('32/6', 38, 17), ('48/0', 38, 18), ('48/3', 38, 19), ('40/21', 39, 20), ('32/17', 40, 20), ('40/21', 42, 20), ('40/22', 43, 21), ('40/24', 47, 22), ('28/3', 47, 23), ('29/0', 55, 23), ('51/4', 55, 24), ('51/6', 58, 25), ('48/21', 58, 26),
         ('32/15', 58, 27), ('49/2', 58, 28), ('53/0', 58, 29), ('53/1', 58, 30), ('49/12', (910, 1), None), ('49/9', 59, 30), ('49/10', 62, 30), ('48/4', 63, 30), ('39/0', 64, 30), ('53/0', 65, 30), ('53/14', 71, 30), ('53/23', 71, 31), ('53/31', 74, 32), ('30/0', 74, 33), ('30/1', 74, 34), ('30/3', 74, 35), ('31/0', 75, 36), ('39/0', 75, 37), ('24/8', 75, 38), ('22/4', (280, 1), None), ('22/0', (270, 1), None), ('22/6', (271, 1), None), ('24/0', (272, 1), None), ('24/15', 77, 38), ('23/2', (279, 1), None), ('23/4', (279, 2), None), ('25/4', 79, 38), ('27/0', 83, 38)]
AREA = {'13/0': 4, '14/0': 6, '16/0': 7, '32/0': 9, '28/0': 10, '50/0': 11, '50/6': 12, '50/17': 13, '50/20': 14, '50/22': 16, '32/5': 17, '48/0': 18, '48/3': 19, '40/21': 20, '40/22': 21, '40/24': 22, '28/3': 23, '51/4': 24, '51/6': 25, '48/21': 26, '32/15': 27, '49/2': 28, '53/0': 29, '53/1': 30, '53/23': 31, '53/31': 32, '30/0': 33, '30/1': 34, '30/3': 35, '31/0': 36, '24/8': 38}
cap = 0
name = sys.argv[1]; snap = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else None; secs = float(sys.argv[3]) if len(sys.argv) > 3 else 100; EXPLORE = 'explore' in sys.argv; last = int(sys.argv[4]) if len(sys.argv) > 4 and not EXPLORE else len(ROUTE)
s = L.Play(name, port=47600 + sum(map(ord, name)) % 90, snapshot=snap); s.helps_here = {}; shut = {}
def usable(k, d):
    """Open as the story stands; of several doors on one tile the one with a met condition counts."""
    if d['need']: return d['need'] <= s.flag(d['flag'])
    return not any(e['need'] and e['need'] <= s.flag(e['flag']) for e in s.doors(k) if (e['x'], e['z']) == (d['x'], d['z']))
def holds(q):
    """The flag conditions of an event, on the flags as they stand."""
    no = False
    for c in q['conds']:
        if c[0] == 0xFE: no = True; continue
        if c[0] in (3, 15):
            l = s.flag((c[1] & 15) << 6 | c[2] >> 2); r = (c[3] - 256 if c[3] > 127 else c[3]) if c[0] == 3 else s.flag((c[2] & 3) << 8 | c[3])
            if {0: l <= r, 16: l >= r, 32: l == r, 48: l != r, 64: l < r, 80: l > r}.get(c[1] & 0xF0, False) == no: return False
        no = False
    return True
def rusted(k, d):
    """A door whose own tile answers with an event ("rusted", "locked by ..."): it does not open as things stand."""
    f = lambda c: (c[1] & 15) << 6 | c[2] >> 2
    lasting = lambda q: k == s.where() or not any(c[0] in (3, 15) and (f(c) < 64 or f(c) == 177) for c in q['conds'])     # (another room's own flags and count of foes are not known here)
    return any(lasting(q) and holds(q) and any(c[0] == 8 and c[1:3] == [d['x'], d['z']] for c in q['conds']) for q in L.EV.get(k, {}).get('triggers', []))
memo = {}; seeking = []
def lock_of(k, d): l = next((q for q in LOCKS.get(k, []) if (q['x'], q['z']) == (d['x'], d['z'])), None); return l['key'] if l and l['state'] in (1, 3) else None
def lock_cost(k, d):
    """A locked door whose key he does not have: another way first; the door of the very key he is looking for: never."""
    i = lock_of(k, d); return 0 if i is None or s.flag(i + 0x1B6) else 1000 if i in seeking else 25
def cost(k, d):
    m = (k, d['to'], d['x'], d['z'], s.step(), s.where(), cap, len(seeking))
    if m not in memo: memo[m] = lock_cost(k, d) + (500 if (k, d['to']) in (('24/13', '23/5'), ('24/8', '24/14')) else 30 if d['layer'] >= 2 else 0) + (300 if AREA.get(d['to'], 0) > cap else 0) + (20 if rusted(k, d) else 0) + (60 if not usable(k, d) else 0)
    return memo[m]
def way(a, b):
    own = getattr(s, 'cache', None) is None
    if own: s.cache = {}                                                # (nothing changes while a route is searched)
    try: return way_(a, b)
    finally:
        if own: s.cache = None
def way_(a, b):
    q = [(0, a, None)]; prev = {}
    while q:
        c, k, p = heapq.heappop(q)
        if k in prev: continue
        prev[k] = p
        if k == b: break
        for d in (s.doors(k) if k in L.GRAPH else []): heapq.heappush(q, (c + 1 + shut.get((k, d['to']), 0) + cost(k, d), d['to'], k))
    if b not in prev: return None
    r = [b]
    while prev[r[-1]]: r.append(prev[r[-1]])
    return r[::-1]
def scenes():
    if s.busy() or not s.pos(): s.advance(); return True
def clear():
    """All foes that can be reached."""
    for _ in range(2 if getattr(s, "weaken", 0) else 4):
        r = s.fight()
        if r is True: return True
        if r == 'scene': scenes(); return False
    s.say('foes left', [(q.get('id'), q.get('currentHP')) for q in s.foes()]); return False
SOURCE = {}   # key or sigil -> (the room where the game gives it, 'chest' or 'foe'): items.json, drops.json (play_drops.py)
for i_, v_ in json.loads((L.HERE / 'items.json').read_text()).items():
    for q_ in v_:
        if q_[1] == 'chest': SOURCE[int(i_)] = (q_[0], 'chest')
for i_, v_ in (json.loads((L.HERE / 'drops.json').read_text()) if (L.HERE / 'drops.json').exists() else {}).items(): SOURCE.setdefault(int(i_), (v_, 'foe'))
fetching = []
def fetch(i, k):
    """Goes for a key or sigil where the game gives it, as a player has to, and comes back to room k. False when that room is beyond a later area of the story or it does not work out."""
    memo.clear(); src = SOURCE.get(i); seeking.append(i); w = src and src[0] not in fetching and way(k, src[0]); own = w and any(all(lock_of(a, d) in seeking for d in s.doors(a) if d['to'] == b) for a, b in zip(w, w[1:]))
    if not w or own or any(AREA.get(a, 0) > cap for a in w): seeking.pop(); s.say('key', i, 'not to be had now, source', src, 'way', w and len(w), 'behind its own door' if own else ''); return False
    fetching.append(src[0]); s.say('=== KEY', i, 'from the', src[1], 'in', src[0], len(w), 'rooms away')
    try:
        goto(src[0])
        for _ in range(4):
            clear(); scenes(); s.free()
            if s.where() != src[0] or s.flag(i + 0x1B6): break
            if src[1] == 'chest': s.chest(); scenes()
            else: s.g.run(60); scenes()
    except L.Stuck as x: s.say('key', i, 'not fetched:', x)
    finally: fetching.pop(); seeking.pop(); memo.clear()
    ok = s.flag(i + 0x1B6); s.say('=== KEY', i, 'fetched' if ok else 'NOT there'); goto(k); return bool(ok)
def key(r, k, to):
    i = int(r.split()[1])
    if not s.flag(i + 0x1B6) and not EXPLORE and fetch(i, k): return
    if not s.flag(i + 0x1B6): give(i, k, to)
def give(i, k, to): memo.clear(); s.help('key or sigil', i, 'given for the door', k, '->', to); s.flag(i + 0x1B6, 2 if i >= 0x1D2 else 1)
tried_key = set()
def through(k, to):
    """One door."""
    s.helps_here.pop((k, to), None)                                     # (at most six helps each time)
    for t in range(9):
        if t == 1 and any(rusted(k, d) for d in s.doors(k) if d['to'] == to):
            if events(k, lambda: s.where() != k, new=True) and s.where() != k: return 'room'
            if any(rusted(k, d) for d in s.doors(k) if d['to'] == to): return 'shut by an event'
        ds = [d for d in s.doors(k) if d['to'] == to and usable(k, d)]
        if not ds: s.say('door not open yet', k, '->', to, [(d['need'], d['flag'], s.flag(d['flag'])) for d in s.doors(k) if d['to'] == to]); return 'closed'
        r = s.lift_out(ds[0]['x'], ds[0]['z']) if ds[0]['layer'] >= 2 else s.walk([(d['x'], d['z']) for d in ds])
        if r == 'late' and ds[0]['layer'] >= 2: s.say('no way up or down here', k, '->', to); return 'late'       # (each try takes minutes)
        if r == 'there':
            p = s.pos(); g = s.geo(); x, z = p[0] // L.T, p[2] // L.T
            for dx, dz in sorted(((1, 0), (-1, 0), (0, 1), (0, -1)), key=lambda v: min(x if v[0] < 0 else 99, z if v[1] < 0 else 99, g['w'] - 1 - x if v[0] > 0 else 99, g['h'] - 1 - z if v[1] > 0 else 99)):
                for _ in range(6):
                    s.steer(dx, dz, 6)
                    if s.busy() or s.where() != k: break
                if s.busy() or s.where() != k: break
        if r in ('room', 'scene', 'there') : scenes()
        if s.where() != k: return 'room'
        if str(r).startswith('locked'):
            if (k, to) not in tried_key or EXPLORE: tried_key.add((k, to)); return r
            key(r, k, to); continue
        s.say('door', k, '->', to, ':', r)
        if s.foes() and t < 1: clear(); scenes()
        elif t >= 1 and events(k, lambda: s.where() != k, new=True):
            if s.where() != k: return 'room'
            s.hurry = 1; continue
        elif s.where() != k: return 'room'
        elif r in ('nopath', 'stuck', 'late') and t >= 1 and s.helps_here.get((k, to), 0) < 6:
            s.helps_here[k, to] = s.helps_here.get((k, to), 0) + 1; s.over_it([(d['x'], d['z']) for d in ds], r)
        elif r in ('nopath', 'sealed', 'stuck', 'late', 'lift is off') and t >= 1: return r
    return 'no'
def goto(b, limit=80):
    for _ in range(limit):
        scenes(); k = s.here()
        if time.time() - s.t > secs: raise SystemExit('time over')
        if k == b: return
        if s.foes(): clear(); scenes()
        if s.where() != k: continue
        w = way(k, b)
        if not w: raise L.Stuck(f'no way from {k} to {b}')
        r = through(k, w[1])
        if r != 'room': shut[(k, w[1])] = shut.get((k, w[1]), 0) + 30; s.say('looking for another way,', k, '->', w[1], r)
        if shut.get((k, w[1]), 0) > 90: raise L.Stuck(f'door {k} -> {w[1]}: {r}')
    raise L.Stuck(f'too many rooms on the way to {b}')
tried = {}
def events(b, done, n=999, new=False):
    """Goes to the places and things of room b that start events, those that move the story on first."""
    for no_, q in sorted(enumerate(L.EV[b]['triggers']), key=lambda q: not any(v >= n for v in q[1]['story'])):
        spots = []; face = who = None; no = False
        for c in q['conds']:
            if c[0] == 0xFE: no = True; continue
            if not no and c[0] in (1, 8): spots = [(c[1], c[2])]; face = c[0] == 8 and spots[0]
            if not no and c[0] == 2: spots = [(x, z) for x in range(c[1], c[1] + c[3]) for z in range(c[2], c[2] + c[4])]
            if not no and c[0] == 6 and c[2] & 16: who = c[3] & 31 if c[4] & 16 else None
            no = False
        if not (spots or who) or not holds(q) or (new and tried.get((b, no_), 0) > 1): continue
        tried[b, no_] = tried.get((b, no_), 0) + 1; g = s.geo(); f = lambda x, z: g['fl'][(z * 4 + 2) * g['W'] + x * 4 + 2] if 0 <= x < g['w'] and 0 <= z < g['h'] else None; at = None
        if face: at = (face[0] * 128 + 64, face[1] * 128 + 64); spots = [(face[0] + i, face[1] + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        elif who:
            a = next((e for e in s.st()['actors'] if e['slot'] == who), None)
            if not a: continue
            at = (a['x'], a['z']); X, Z = a['x'] // 128, a['z'] // 128; spots = [(x, z) for x in range(X - 1, X + 2) for z in range(Z - 1, Z + 2) if f(x, z) is not None and abs(f(x, z) - a['y']) < 80 and math.hypot(x * 128 + 64 - a['x'], z * 128 + 64 - a['z']) < 190]
        spots = [c for c in spots if f(*c) is not None and f(*c) > -1500 or c == face]
        if not spots: continue
        s.say('event', no_, hex(q['event']), 'steps', q['story'], 'at', spots[:4], 'thing' if who else 'facing' if face else ''); r = s.walk(spots)
        if str(r).startswith('locked'): key(r, b, spots[0]); r = s.walk(spots)
        if r in ('nopath', 'stuck', 'late'): s.over_it(spots, 'event ' + r); r = s.walk(spots)
        for t in range(5 if at else 0):
            if s.where() != b or s.busy() or not s.pos(): break
            p = s.pos(); s.sheathe(); s.steer(at[0] - p[0], at[1] - p[2], 4 + 3 * t); s.pulse('cross', 40)
        r2 = scenes() or (s.g.run(20), scenes())[1]; s.say('   ', r, 'scene' if r2 else 'nothing happens')
        if done(): return True
        if s.where() != b: return done()
        if new and r2: return True
    return False
def reached(n, ar): return (n is None or (s.flag(n[0]) >= n[1] if isinstance(n, tuple) else s.step() >= n)) and (ar is None or s.flag(187) >= ar)
def event(b, n, ar):
    """Reaches story step n and area number ar in room b: its scenes, its foes, the places that start events."""
    ok = lambda: reached(n, ar)
    for t in range(5):
        scenes(); s.here()
        if ok(): return
        if s.where() != b: goto(b)
        clear(); scenes()
        if isinstance(n, tuple) and 896 <= n[0] < 928: s.chest(); scenes()
        for _ in range(4):
            if ok(): return
            s.g.run(60); scenes()
        if ok(): return
        if events(b, ok, n if isinstance(n, int) else 999): return
    raise L.Stuck(f'step {n} area {ar} do not come in {b}: step {s.step()} area {s.flag(187)}')
KEYS = {}     # room -> the keys and sigils in its chest
for i_, v_ in json.loads((L.HERE / 'items.json').read_text()).items():
    for q_ in v_:
        if q_[1] == 'chest': KEYS.setdefault(q_[0], set()).add(int(i_))
LOCKS = json.loads((L.HERE / 'locks.json').read_text()); SEEN = L.HERE / 'visited.json'
def closed(k, d, off):
    """Why this door cannot be used now, or None."""
    if off.get((k, d['to']), 0) >= 2: return 'could not get through'
    if not usable(k, d): return f"story flag {d['flag']} below {d['need']}" if d['need'] else 'another door on this tile'
    l = next((q for q in LOCKS.get(k, []) if (q['x'], q['z']) == (d['x'], d['z'])), None)
    if l and l['state'] in (1, 3) and not s.flag(l['key'] + 0x1B6): return f"key or sigil {l['key']}"
    return None
def explore():
    """Room after room: always the nearest one not seen yet that can be reached as things stand. No keys are given."""
    seen = json.loads(SEEN.read_text()) if SEEN.exists() else {}; off = {}; real = [k for k, v in L.GRAPH.items() if any((d[0], d[1]) != (0, 255) for d in v['doors'])]; n0 = len(seen); back = set(); rest = False
    while time.time() - s.t < secs:
        scenes(); k = s.here(); shut.clear()
        if k not in seen:
            r = dict(step=s.step(), foes=len(s.foes()), helps=len(s.helped)); clear(); scenes()
            if s.where() == k: r['chest'] = s.chest(); scenes()
            if s.where() == k and not any(q['story'] for q in L.EV[k]['triggers'] if holds(q)): events(k, lambda: False, new=True); scenes()
            r['helps'] = len(s.helped) - r['helps']; seen[k] = r; SEEN.write_text(json.dumps(seen, indent=0)); s.say('SEEN', k, r, len(seen), 'rooms')
            continue
        if (k in back or (rest and 'story' in seen[k])) and 'chest' not in seen[k]:                    # a room the story only passed through: its chest now
            clear(); scenes()
            if s.where() == k: seen[k]['chest'] = s.chest(); scenes(); SEEN.write_text(json.dumps(seen, indent=0)); s.say('CHEST', k, seen[k]['chest'], 'keys', [i for i in sorted(KEYS.get(k, ())) if s.flag(i + 0x1B6)])
            else: seen[k]['chest'] = 'left the room'
            off.clear(); continue
        s.cache = {}; q = [(0, k)]; prev = {k: None}; dist = {k: 0}; goal = None                     # the nearest room not seen, or with a key left behind in its chest; when there is none, the story rooms' other chests
        back = {a for a, i in KEYS.items() if a in seen and 'chest' not in seen[a] and any(not s.flag(n + 0x1B6) for n in i)}
        while q:
            c, a = heapq.heappop(q)
            if (a not in seen or a in back or (rest and 'story' in seen[a] and 'chest' not in seen[a])) and a != k: goal = a; break
            for d in (s.doors(a) if a in L.GRAPH else []):
                if d['to'] not in L.GRAPH or closed(a, d, off): continue
                e = c + 1 + (5 if d['layer'] >= 2 else 0) + (3 if rusted(a, d) else 0)
                if e < dist.get(d['to'], 1e9): dist[d['to']] = e; prev[d['to']] = a; heapq.heappush(q, (e, d['to']))
        s.cache = None
        if not goal and not rest: rest = True; off.clear(); s.say('NO MORE NEW ROOMS from here:', len(seen), 'of', len(real), '; now the chests of the story rooms'); continue
        if not goal: break
        w = [goal]
        while prev[w[-1]]: w.append(prev[w[-1]])
        r = through(k, w[-2])
        if r != 'room': off[k, w[-2]] = off.get((k, w[-2]), 0) + 1; s.say('no way yet', k, '->', w[-2], r)
        if off.get((k, w[-2]), 0) >= 1 and s.where() == k and L.os.environ.get('JUMP', '1') != '0':     # the door is open for a player, this script does not get there: set down in the room behind it
            z_, r_ = map(int, w[-2].split('/')); s.help('jumped into the next room', k, '->', w[-2]); s.g.call('room_goto', zone=z_, room=r_, enemies=True, scripts=True)
            for _ in range(300):
                s.g.run(4)
                if s.where() == w[-2]: off.pop((k, w[-2])); break
            s.g.run(60)
    left = [k for k in real if k not in seen]; s.say('EXPLORED', len(seen) - n0, 'new,', len(seen), 'of', len(real), 'left', len(left)); why = {}
    for k in seen:
        for d in s.doors(k) if k in L.GRAPH else []:
            if d['to'] in left: why.setdefault(closed(k, d, off) or 'open', set()).add(f"{k}->{d['to']}")
    for x in sorted(why): s.say('   ', x, sorted(why[x])[:12])
try:
    if EXPLORE: cap = 99; s.weaken = 1; s.strong(True); explore(); raise SystemExit('explored')
    if not snap: s.g.press('start', vsyncs=4, settle=60); s.advance(limit=60000, quiet=150)
    while s.step() == 0 and s.where() != '9/0':          # the prologue: a fight, scenes
        scenes(); s.here(); clear(); s.g.run(60); scenes()
        if time.time() - s.t > secs: raise SystemExit('time over')
    cap = s.flag(187)
    for i in map(int, filter(None, L.os.environ.get('FETCH', '').split(','))):   # FETCH=476,477: keys a stopped run was on its way to
        if not s.flag(i + 0x1B6): fetch(i, s.here())
    s.strong(True); start_i = int(sys.argv[5]) if len(sys.argv) > 5 else -1; done_i = start_i
    here_i = 0
    for i, (b, n, ar) in enumerate(ROUTE):             # where the story stands: the first goal not reached
        if n is not None and not reached(n, ar) and not isinstance(n, tuple): here_i = i; break
    while here_i and (ROUTE[here_i - 1][1] is None or isinstance(ROUTE[here_i - 1][1], tuple) and not reached(*ROUTE[here_i - 1][1:])) and (s.where() != ROUTE[here_i][0] or ROUTE[here_i - 1][1]): here_i -= 1
    if len(sys.argv) > 5: here_i = int(sys.argv[5])
    for i, (b, n, ar) in enumerate(ROUTE):
        if i < here_i: continue
        if i > last: break
        nr = next((x for x in ROUTE[i:] if x[2] is not None), None); cap = nr[2] if nr else 0; shut.clear()
        if n is not None and reached(n, ar): continue
        s.say('=== GOAL', i, b, 'step', n, 'area', ar); goto(b)
        if n is not None: event(b, n, ar); s.say('=== DONE', b, 'step', s.step(), 'area', s.flag(187))
    s.say('ALL GOALS REACHED'); s.save(s.where())
    if last >= len(ROUTE): s.ending = 1; s.say('THE END, title screen reached' if s.finale() else 'the title screen did not come')
except SystemExit as x: s.say('PAUSED', x, 'at', s.where(), 'step', s.step()); s.save(s.where())
except BaseException as x:
    import traceback; s.say('STOPPED', type(x).__name__, x); traceback.print_exc()
    try: s.say('at', s.where(), s.pos(), 'step', s.step(), 'foes', [(q.get('id'), q.get('currentHP')) for q in s.foes()]); s.save(s.where())
    except Exception as y: s.say('the game no longer answers', y)
bad = [l for l in L.P.log_tail(s.g, 400000).splitlines() if any(w in l for w in ('UNIMPLEMENTED', 'crash', 'stack]', 'Segm', 'assert', 'refused'))]
s.say('log findings', len(bad), bad[-4:]); s.say('helps', len(s.helped)); s.say('running jumps ok/missed', getattr(s, 'gapped', None)); s.say('rooms', len(set(s.rooms))); s.say('last state', getattr(s, 'last', None)); L.P.finish(s.g)
