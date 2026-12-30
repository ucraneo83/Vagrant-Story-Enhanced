"""Plays the PC version by script with real button presses, no graphics needed: scenes, walking by the room's own floor heights, doors, fights. Every help it uses is written down in the log (HELP).
The game runs in steps, so the same presses give the same play. A save state is kept at every new room (OUT/states)."""
import sys, os, json, math, struct, time, pathlib, heapq; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
HERE = pathlib.Path.home() / 'vs/play' if P.LINUX else P.OUTDIR / 'play'; GRAPH = json.loads((HERE / 'graph.json').read_text()); EV = json.loads((HERE / 'triggers.json').read_text()); LEN = {k: v['doors'] for k, v in EV.items()}; T = 128
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}
D = {0: ['down'], 0x800: ['up'], 0x400: ['left'], 0xC00: ['right'], 0x200: ['down', 'left'], 0xE00: ['down', 'right'], 0x600: ['up', 'left'], 0xA00: ['up', 'right']}
class Stuck(Exception): pass
def pack(f):
    """A finished .ppm picture rewritten as .png (about a third of the size)."""
    import zlib
    if not f or not f.exists(): return
    b = f.read_bytes(); h = b.split(b'\n', 3); w, n = map(int, h[1].split()); d = h[3]; r = 3 * w; c = lambda k, v: struct.pack('>I', len(v)) + k + v + struct.pack('>I', zlib.crc32(k + v))
    if len(d) < r * n: return
    f.with_suffix('.png').write_bytes(b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>2I5B', w, n, 8, 2, 0, 0, 0)) + c(b'IDAT', zlib.compress(b''.join(b'\0' + d[i * r:i * r + r] for i in range(n)), 1)) + c(b'IEND', b'')); f.unlink()
class Play:
    def __init__(s, name, port=47411, snapshot=None, env=None, raw=False, **kw):
        e = {'ROOD_RENDERER': 'null', **(env or {})}; s.look = os.environ.get('LOOK'); s.god = os.environ.get('GOD', '1') != '0' and not raw; s.pics = int(os.environ.get('PICS', '0')); s.ticks = s.shown = s.npic = 0
        if s.look:                                             # LOOK=handheld (balanced ...): with the picture on, as the player has it; on Windows with the real graphics card
            o = P.OUTDIR / f'look_{name}'; (o / 'pd/enhanced.look').mkdir(parents=True, exist_ok=True); (o / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': 'remastered', 'quality': s.look})); (o / 's.cfg').write_text((pathlib.Path(__file__).resolve().parents[1] / f'pc/defaults/{s.look}.cfg').read_text())
            e.update({'ROOD_RENDERER': 'vulkan', 'ROOD_SETTINGS': str(o / 's.cfg'), 'ROOD_PLUGIN_DATA': str(o / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': 'xbox', 'ROOD_GI': None, 'SDL_VIDEO_DRIVER': os.environ.get('VIDEO', 'offscreen') or None}); kw.setdefault('window', '640x400'); kw.setdefault('wait', 170)
        if snapshot: e['ROOD_SNAPSHOT'] = str(snapshot)
        SH = os.environ.get('SHADERS')                                      # (SHADERS=folder: shaders to try without a build, as VS_SHADERS in scene_more_pc.py)
        if SH: e['ROOD_SHADERS'] = str(pathlib.Path(SH).resolve())
        s.g = P.start(name, port=port, fast=True, env=e, **kw); s.g.sock.settimeout(60); s.states = HERE / 'states'; s.states.mkdir(exist_ok=True, parents=True); s.logf = open(HERE / f'{name}.log', 'a'); s.name = name; s.bad = {}; s.closed = set(); s.room = None; s.t = time.time(); s.rooms = []; s.helped = []
        if not snapshot: s.g.wait_title(timeout=170)
        s.g.pause()
        if SH: [os.utime(f) for f in pathlib.Path(SH).iterdir()]; time.sleep(10); s.g.run(4); print([l[:160] for l in P.log_tail(s.g, 9000).splitlines() if 'hader' in l][-3:])
        if snapshot and not raw: s.scripts_back()
        if s.god: s.godmode(); s.help('God mode on (the option of the game, testing)')
        run = s.g.run
        if s.pics: s.picdir = HERE / f'pics_{name}'; s.picdir.mkdir(exist_ok=True)
        fine = list(map(int, os.environ['FINE'].split(','))) if os.environ.get('FINE') else None       # (FINE=STEP,FROM,TO: between these vsyncs of the run a picture every STEP; the presses stay the same)
        def counted(n):
            if fine and s.ticks + n > fine[1] and s.ticks < fine[2]:
                while n > 0: m = min(n, fine[0]); r = run(m); s.ticks += m; n -= m; s.shown = -999; s.peek()
                return r
            r = run(n); s.ticks += n; s.peek(); return r
        s.g.run = counted
    def godmode(s): s.g.write(NM['pc_enh_god'], struct.pack('<i', 1))
    def room_left(s):
        """Pictures and states are only kept while the drive has more than 3 GB free."""
        import shutil; ok = shutil.disk_usage(HERE).free > 3 << 30
        if not ok and not getattr(s, 'full', 0): s.full = 1; s.say('LITTLE DISK SPACE: no more pictures or states from here on')
        return ok
    def peek(s):
        """PICS=n: every n vsyncs of play the picture as shown is kept (NNNN_zone_room_step_what.ppm; play_sheets.py puts them on sheets to look at)."""
        if not s.pics or s.ticks - s.shown < s.pics: return
        s.shown = s.ticks; s.npic += 1
        if not s.room_left(): return
        try:
            q = s.st(); what = 'scene' if s.busy() or not q['player'] else 'fight' if s.battle() else 'walk'
            pack(getattr(s, 'pic', None)); s.pic = (s.picdir / f"{s.npic:04}_{q['zone']:02}_{q['room']:02}_s{s.step():02}_{what}.ppm").resolve(); s.g.call('present_dump', path=str(s.pic))
        except Exception as x: s.note('no picture', s.npic, str(x)[:120])
    def scripts_back(s):
        """A save state loaded in a new process lacks the length of the room's script section (event_scripts.cpp door_section_len): every room script is refused and its trigger starts it again for ever. Only the development save states; put back here."""
        n = LEN.get(s.where(), 0); a = next((v for k, v in NM.items() if k.endswith('door_section_lenE') or k == 'door_section_len'), None)
        if a is None: raise SystemExit('door_section_len not in the symbol list')
        s.g.write(a, struct.pack('<I', n))
    def say(s, *a): m = f'[{time.time() - s.t:6.0f}s] ' + ' '.join(str(x) for x in a); print(m, flush=True); s.logf.write(m + '\n'); s.logf.flush()
    def note(s, *a): s.logf.write('        ' + ' '.join(str(x) for x in a) + '\n')
    def help(s, *a): s.helped.append(a); s.say('HELP', *a)
    # ---- reading the game
    def rd(s, a, n): return bytes(s.g.read(NM[a] if isinstance(a, str) else a, n))
    def u(s, a, n=4): return int.from_bytes(s.rd(a, n), 'little')
    def i(s, a, n=4): return int.from_bytes(s.rd(a, n), 'little', signed=True)
    def st(s): return s.g.state()
    def flag(s, k, v=None):
        c = getattr(s, 'cache', None)                      # (while a route is searched nothing changes: each flag is read once)
        if v is None and c is not None:
            if k not in c: c[k] = s.g.call('state_flag', id=k)['value']
            return c[k]
        r = s.g.call('state_flag', id=k) if v is None else s.g.call('state_flag', id=k, value=v); return r['value']
    def step(s): return s.flag(130)
    def busy(s): return s.u('vs_event_playbackPhase', 1) != 0 or s.u('vs_battle_screenTransitionStep') != 0 or s.u('vs_battle_execMode') == 3
    def where(s):
        c = getattr(s, 'cache', None)
        if c is not None and 'where' in c: return c['where']
        q = s.st(); r = f"{q['zone']}/{q['room']}"
        if c is not None: c['where'] = r
        return r
    def pos(s):
        q = s.st(); p = q['player']
        if q.get('game_over'): raise Stuck('Game Over')
        if getattr(s, 'mighty', 0) and p and 0 < q['hp'] < 500: s.strong()       # (poison)
        if getattr(s, 'mighty', 0) and not getattr(s, 'ending', 0) and q['zone'] == 3 and s.step() == 0: raise Stuck('back at the beginning: he died')
        return p and (p['x'], p['y'], p['z'])
    def foes(s):
        r = []; st = s.st(); bodies = {e['slot'] for e in st['actors']}; dummy = (st['zone'], st['room']) == (9, 17)     # (crates and other things have a record too, but no body)
        for q in s.g.call('battle_state')['actors']:
            a = q.get('actor') or {}
            if dummy and (a.get('maxHP') or a.get('currentHP') or 0) > 900: continue      # (the practice dummy: it does nothing and takes 180 blows)
            if a.get('id') in bodies and a.get('unk34') and a.get('id') and (a.get('currentHP') or 0) > 0: r.append(a)
        return r
    def doors(s, k): return [dict(to=f'{d[0]}/{d[1]}', x=(d[2] | d[3] << 8) & 31, z=(d[2] | d[3] << 8) >> 5 & 31, layer=(d[2] | d[3] << 8) >> 10 & 7, need=d[4], flag=(d[6] | d[7] << 8) & 1023) for d in GRAPH[k]['doors']]
    # ---- the room as the game sees it: floors in quarters of a tile, closed cells, doors with their locks, places that start events
    def geo(s):
        R = NM['vs_battle_roomData']; q = s.rd(R, 104 + 24 * 8); p = lambda k: int.from_bytes(q[104 + 8 * k:112 + 8 * k], 'little'); L = struct.unpack('<24I', q[4:100])
        if not p(1): return None
        head = s.rd(p(1), 8); w, h, o = struct.unpack('<3h', head[:6]); n = struct.unpack('<h', head[6:])[0]; n = n if n == w * h else w * h
        col = s.rd(p(1), max(L[1], 8 + 4 * n)); cells = struct.unpack(f'<{2 * n}H', col[8:8 + 4 * n]); pat = col[8 + 4 * n:]; fl = []; ce = []
        for layer, out in ((0, fl), (1, ce)):
            for z in range(h * 4):
                for x in range(w * 4):
                    c = cells[layer * n + (z >> 2) * w + (x >> 2)]; k = (c & 0x7ff) * 16 + (z & 3) * 4 + (x & 3); v = pat[k] if k < len(pat) else 0x80; hc = (v + ((c & 0xf800) >> 9)) & 0x7f
                    out.append(None if (v & 0x80 or hc == 0x7f) and not layer else (o - 2 * hc) * 8)      # (0x7f: solid wall)
        things = []
        for i, a in enumerate(struct.unpack('<16Q', s.rd('vs_field_gimmickInstances', 128))):       # crates: he stands on their tops
            if not a: continue
            b = s.rd(a, 40); mode, X, Y, Z = struct.unpack('<4h', b[26:34]); solid = not b[8] & 1 and not b[9] & 15 and mode != 0xFE; things.append((i, X // T, Z // T, Y, solid))
            if solid and 0 <= X // T < w and 0 <= Z // T < h:
                for zz in range(4):
                    for xx in range(4):
                        n1 = (Z // T * 4 + zz) * w * 4 + X // T * 4 + xx; fl[n1] = Y - 128 if fl[n1] is None else min(fl[n1], Y - 128)
        s3 = struct.unpack(f'<{w * h}I', s.rd(p(2), 4 * w * h)); pit = getattr(s, 'pits', {}).get(s.where(), ())      # (a room he has fallen in: tiles of the pit's kind have no floor)
        if pit: fl = [None if f is not None and f > -16 and s3[(i // (w * 4) >> 2) * w + (i % (w * 4) >> 2)] & 15 in pit else f for i, f in enumerate(fl)]
        a = s.rd(p(9), L[9]) if p(9) and L[9] else b''; t = s.rd(p(8), L[8]) if p(8) and L[8] else b''
        locks = [dict(zip(('x', 'z', 'layer', 'kind', 'state', 'fx', 'par', 'fade', 'key', 'open', 'link', 'trig', 'delay'), struct.unpack('<4h2B2B3h2B', a[i:i + 20])), at=p(9) + i) for i in range(0, len(a) - 19, 20)]
        trig = [dict(zip(('x', 'z', 'layer', 'kind', 'val', 'par', 'fade'), struct.unpack('<5h2B', t[i:i + 12]))) for i in range(0, len(t) - 11, 12)]
        return dict(w=w, h=h, W=w * 4, H=h * 4, fl=fl, ce=ce, s3=s3, locks=locks, trig=trig, things=things)
    def lifts(s):
        """The room's moving platforms: their stops (tile centre, height) and where they are now."""
        q = s.rd(NM['vs_battle_roomData'], 104 + 24 * 8); a = int.from_bytes(q[104 + 8 * 17:112 + 8 * 17], 'little'); n = int.from_bytes(q[4 + 4 * 17:8 + 4 * 17], 'little'); r = []
        if not a or not n: return r
        b = s.rd(a, n); f = lambda t: (t[0] // 4096, -t[1] // 4096, t[2] // 4096)
        for i in range(0, n - 183, 184):
            c, d = struct.unpack('<2I', b[i:i + 8]); e = c >> 10 & 3; r.append(dict(hidden=c >> 9 & 1, wait=d & 1, ticks=d >> 16, pos=f(struct.unpack('<3i', b[i + 168:i + 180])), stops=[f(struct.unpack('<3i', b[i + 8 + 16 * j:i + 20 + 16 * j])) for j in range(max(e, 1) + 1)]))
        return r
    # ---- moving
    def steer(s, dx, dz, n=6, more=()):
        yaw = s.i('vs_battle_cameraCurrentSpherical.values.yaw' if 'vs_battle_cameraCurrentSpherical.values.yaw' in NM else 'vs_battle_cameraCurrentSpherical')
        def dot(d): th = (d + yaw + 0x800) * math.pi / 2048; return -math.sin(th) * dx - math.cos(th) * dz
        s.g.hold(D[max(D, key=dot)] + list(more), n)
    climb, leap, gaps = 40, 330, True
    def path(s, goals, g=None):
        """Cheapest way over the quarter tiles to one of the goal tiles; a list of (x, z) quarters. Jumps are dear, closed doors allowed."""
        g = g or s.geo(); p = s.pos()
        if not g or not p: return None
        W, H, fl, ce, s3, w = g['W'], g['H'], g['fl'], g['ce'], g['s3'], g['w']; k = s.where(); bad = s.bad.setdefault(k, {}); goals = set(goals); a = (p[0] // 32, p[2] // 32); q = [(0, a)]; prev = {a: None}; cost = {a: 0}; end = None
        occ = {(e['x'] // 32 + i, e['z'] // 32 + j) for e in s.st()['actors'] if e['slot'] for i in range(-3, 4) for j in range(-3, 4)}
        signs = {(c[1], c[2]) for q in EV[k]['triggers'] for c in q['conds'] if c[0] == 8} - goals; ways = {(d['x'], d['z']) for d in s.doors(k)} - goals
        def near(x, z, y):
            c = 0
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                X, Z = x + i, z + j
                f = fl[Z * W + X] if 0 <= X < W and 0 <= Z < H else None
                if f is None or y - f > s.climb: c += 2.5
                elif f - y > 100: c += 1.5
            return c
        nc = {}; lifts = [l for l in s.lifts() if not l['hidden']]; ring = {}
        for i, l in enumerate(lifts):
            for j, (X, Y, Z) in enumerate(l['stops']):
                tx, tz = X // T * 4, Z // T * 4
                for t in range(4):
                    for m in ((tx - 1, tz + t), (tx + 4, tz + t), (tx + t, tz - 1), (tx + t, tz + 4)): ring.setdefault(m, []).append((i, j, Y))
        while q:
            c, n = heapq.heappop(q)
            if c > cost[n]: continue
            if len(n) == 3:                                    # on a lift: to its other stops, off it
                l = lifts[n[1]]; Y = l['stops'][n[2]][1]
                for j in range(len(l['stops'])):
                    m = (-9, n[1], j)
                    if j != n[2] and c + 30 < cost.get(m, 1e9): cost[m] = c + 30; prev[m] = n; heapq.heappush(q, (c + 30, m))
                for m, r in ring.items():
                    if (n[1], n[2], Y) in r and 0 <= m[0] < W and 0 <= m[1] < H and fl[m[1] * W + m[0]] is not None and Y - fl[m[1] * W + m[0]] <= s.climb and prev[n] != m:
                        e = c + 5 + (20 if fl[m[1] * W + m[0]] - Y > 60 else 0)
                        if e < cost.get(m, 1e9): cost[m] = e; prev[m] = n; heapq.heappush(q, (e, m))
                continue
            if (n[0] >> 2, n[1] >> 2) in goals: end = n; break
            for i, j, Y in ring.get(n, ()):
                f = fl[n[1] * W + n[0]]; m = (-9, i, j); e = c + 40
                if f is not None and -300 < f - Y <= s.climb and e < cost.get(m, 1e9): cost[m] = e; prev[m] = n; heapq.heappush(q, (e, m))
            y = fl[n[1] * W + n[0]]; y = p[1] if y is None else y
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if s.gaps else ():        # a running jump over a gap: up to three and a half tiles, landing on or hanging from the other side
                X, Z = n[0] + dx, n[1] + dz
                if not (0 <= X < W and 0 <= Z < H) or fl[Z * W + X] is None or fl[Z * W + X] - y < 60 or any(not (0 <= n[0] - dx * t < W and 0 <= n[1] - dz * t < H) or fl[(n[1] - dz * t) * W + n[0] - dx * t] is None or abs(fl[(n[1] - dz * t) * W + n[0] - dx * t] - y) > 40 for t in (1, 2)): continue
                for t in range(3, 15):
                    X, Z = n[0] + dx * t, n[1] + dz * t; f = fl[Z * W + X] if 0 <= X < W and 0 <= Z < H else None
                    if f is None or y - f > 330 or (y - f > 0 and y - f > 330 - (t - 3) * 30): break
                    if f - y < 60:
                        e = c + 90 + t * 3 + (12 if t > 11 else 0) + 25 * bad.get(('gap', n, (X, Z)), 0)
                        if y - f <= 330 - (t - 3) * 30 and e < cost.get((X, Z), 1e9): cost[(X, Z)] = e; prev[(X, Z)] = n; heapq.heappush(q, (e, (X, Z)))
                        break
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                x, z = n[0] + dx, n[1] + dz
                if not (0 <= x < W and 0 <= z < H): continue
                f = fl[z * W + x]
                if f is None: continue
                up = y - f                                     # (up is negative y)
                if up > s.leap or (f - ce[z * W + x] < 130 and ce[z * W + x] > -2000 and ce[z * W + x] <= 0): continue
                if dx and dz and (up > s.climb or any(fl[Z * W + X] is None or y - fl[Z * W + X] > s.climb for X, Z in ((x, n[1]), (n[0], z)))): continue
                cell = s3[(z >> 2) * w + (x >> 2)]; m = (x, z)
                if m not in nc: nc[m] = near(x, z, f)
                e = c + (1.4 if dx and dz else 1) + nc[m] + (60 + up / 4 if up > s.climb else 0) + (4 if up < -60 else 0) + (12 if cell >> 10 & 7 == 5 else 0) + (400 if cell >> 17 & 1 else 0) + (60 if m in occ else 0) + (25 if (x >> 2, z >> 2) in signs else 0) + (300 if (x >> 2, z >> 2) in ways else 0) + bad.get((x >> 1, z >> 1), 0)
                if e < cost.get(m, 1e9): cost[m] = e; prev[m] = n; heapq.heappush(q, (e, m))
        if end is None: return None
        r = []; n = end
        while n: r.append(n); n = prev[n]
        return r[::-1]
    # ---- being strong: the walk is about the way through the game, not about the skill of a script
    def reward(s):
        """A reward list in a scene: take all (Square), leave behind what does not fit (Cross, up to Yes, Circle); back out of the inventory first when it is open behind the list."""
        on = lambda: s.u('_cameraMode') == 4                        # (the list's own counters cannot be read on Windows: they stay 0 there)
        s.lighten(40); s.g.run(80); s.rewards = getattr(s, 'rewards', 0) + 1
        if s.rewards % 4 == 0: [s.g.press('cross', vsyncs=4, settle=86) for _ in range(s.rewards // 4 % 5)]
        if on(): s.g.press('square', vsyncs=4, settle=70)
        if on():
            for b, w in (('cross', 80), ('up', 40), ('circle', 90)): s.g.press(b, vsyncs=4, settle=w)
        s.note('reward list', 'still open' if on() else 'closed')
        if not on(): s.rewards = 0
    def lighten(s, limit=44):
        """Help: throws ordinary items out of a nearly full bag (64 places), as a player does; a key that does not fit cannot be left behind and its list never closes. Keys and sigils (over 457) stay."""
        a = NM['vs_main_inventory'] + 0xE00; b = s.rd(a, 256); full = [i for i in range(64) if b[4 * i] | b[4 * i + 1] << 8]
        if len(full) <= limit: return
        out = [i for i in full if (b[4 * i] | b[4 * i + 1] << 8) < 458][8:]
        for i in out: s.g.write(a + 4 * i, bytes(4))
        s.help('bag lightened:', len(out), 'of', len(full), 'items thrown away')
    def me(s): return s.u(s.u('vs_battle_actors', 8) + 64, 8)
    def strong(s, first=False):
        a = s.me()
        if not a: return
        s.g.write(a + 24, struct.pack('<4H', 999, 999, 500, 500)); s.g.write(a + 32, struct.pack('<H', 0)); s.g.write(a + 34, struct.pack('<6H', *([400] * 6)))
        if first: s.mighty = 1; s.help('Ashley made strong: 999 HP, 500 MP, strength, intelligence and agility 400; HP refilled during fights')
    # ---- scenes
    def pulse(s, b='circle', settle=26): s.g.press(b, vsyncs=3, settle=settle)
    def over(s): return s.st().get('game_over')
    def advance(s, limit=30000, quiet=30):
        """Through scenes and dialogue until nothing has run for `quiet` vsyncs. Circle is pressed only while a script runs (else he draws his weapon)."""
        n = still = same = 0; seen = None; ran = False
        while n < limit:
            q = s.st(); w = (q['zone'], q['room'], s.step())
            if w != seen: s.say('scene' if seen else 'at', f'{w[0]}/{w[1]}', 'story step', w[2]) if seen else None; seen = w
            if q.get('game_over'): raise Stuck('Game Over')
            if s.busy() and s.u('_cameraMode') == 4:       # a reward list: not the confirm button, which opens Organize
                s.reward(); n += 400; still = 0; ran = True; continue
            if s.busy() or not q['player']:
                s.pulse(); n += 29; still = 0; ran = True; same += 1; c = s.u('vs_event_threadCursors', 8)
                if c != getattr(s, 'cur', None): s.cur = c; same = 0
                if same and same % 40 == 0 and s.u('_lootListCount', 1):      # a reward list in a scene, the bag full: take what fits, leave the rest
                    s.note('reward list in a scene', s.u('_lootListCount', 1)); s.lighten(0)
                    for _ in range(6):                                    # (in the inventory behind the list: back out of it first)
                        if s.u('_cameraMode') != 4 or s.u('_showLoot', 1): break
                        s.g.press('cross', vsyncs=4, settle=86); n += 90
                    for b in ('square',) + ('cross',) * (1 + same // 40 % 4) + ('up', 'circle'): s.g.press(b, vsyncs=4, settle=50); n += 54
            else:
                s.g.run(15); n += 15; still += 15
                if still >= quiet: return ran
        raise Stuck(f'a scene does not end: {seen} phase {s.u("vs_event_playbackPhase", 1)}')
    # ---- doors and walking
    def here(s):
        k = s.where()
        if k != s.room:
            if s.god and s.i('pc_enh_god') != 1: s.say('GOD MODE HAD GONE OFF in', k); s.godmode()
            s.lighten(); s.room = k; s.rooms.append(k); s.say('ROOM', k, 'step', s.step(), 'foes', len(s.foes()) if s.pos() else '?', 'steps', s.ticks); s.save(k)
        return k
    def save(s, k):
        f = s.states / f'{s.name}_{len(s.rooms):03}_{k.replace("/", "_")}_s{s.step():02}.snap'
        while f.exists(): f = f.with_name(f.stem + 'x.snap')
        if not s.room_left(): return
        try:
            s.g.call('snapshot', action='save', path=str(f)); s.last = f; s.kept = getattr(s, 'kept', []) + [f]
            if len(s.kept) > 15:                                   # (12 MB each: the last 15 stay, and every tenth)
                o = s.kept.pop(0); s.nkept = getattr(s, 'nkept', 0) + 1
                if s.nkept % 10: o.unlink(missing_ok=True)
        except Exception as x: s.say('no save state', str(x)[:120])
    def free(s):
        """Out of an open targeting sphere or a running blow, so that he can walk."""
        for t in range(6):
            for _ in range(15):
                if s.busy() or s.u('vs_battle_execMode') == 1: return
                if s.u('_cameraMode') == 12: s.loot()
                s.g.run(6)
            s.g.press('circle' if t == 3 else 'cross', vsyncs=3, settle=30)
    def loot(s):
        """The list of what a foe dropped: everything that fits is taken, the rest left behind (Cross, Yes)."""
        on = lambda: s.u('_cameraMode') == 12 and s.u('vs_battle_execMode') == 2
        for t in range(8):
            s.g.press('square', vsyncs=4, settle=50)
            for _ in range(6):
                if not on(): return
                s.g.run(10)
            left = s.u('_lootListCount', 1); s.note('left behind', left)
            for b in ('cross',) * (1 + t % 4) + ('up', 'circle'):
                s.g.press(b, vsyncs=4, settle=50)
                if not on(): return
            s.g.run(40)
        raise Stuck('the loot list does not close')
    def place(s, what, v):
        """Ashley's own position or facing, written at its place in his record (the Windows build has no table of names for it)."""
        r = s.u('vs_actors_actorRecords', 8); at = {'x': 0x1C, 'y': 0x1E, 'z': 0x20, 'facing': 0x26}[what]; p = s.st()['player']; now = struct.unpack('<h', s.rd(r + at, 2))[0]
        if p and abs((now - p[what] + 2048) % 4096 - 2048 if what == 'facing' else now - p[what]) > 8: raise Stuck(f'the place of {what} in the record is not where it was: {now} {p[what]}')
        s.g.write(r + at, struct.pack('<h', v if v < 32768 else v - 65536))
    def put(s, c):
        """Help: Ashley set down on a quarter tile he cannot reach by himself."""
        g = s.geo(); f = g['fl'][c[1] * g['W'] + c[0]]
        for a, v in zip('xyz', (c[0] * 32 + 16, f - 4, c[1] * 32 + 16)): s.place(a, v)
        s.g.run(30)
    def over_it(s, goals, why):
        """Help: past the first place on the way that needs more than walking, jumping and lifts (stacked crates and the like)."""
        goals = [goals] if isinstance(goals, tuple) else list(goals); k = s.where(); p = s.pos(); g = s.geo(); old = s.leap; s.leap = 5000; s.gaps = False; s.bad[k] = {}; w = s.path(goals, g); s.leap = old; s.gaps = True
        if not w:                                              # no floor leads there: set down at the goal itself
            c = next(((x * 4 + 1, z * 4 + 1) for x, z in goals if g['fl'][(z * 4 + 1) * g['W'] + x * 4 + 1] is not None), None)
            if not c: s.say('no way at all', k, goals); return False
            s.put(c); s.help('placed at the goal, no way found', why, k, 'from', p, 'to', s.pos()); return True
        F = lambda q: g['fl'][q[1] * g['W'] + q[0]]; i = next((i for i in range(1, len(w)) if len(w[i]) == 2 and len(w[i - 1]) == 2 and F(w[i - 1]) is not None and F(w[i - 1]) - F(w[i]) > s.leap), None)
        if i is None: i = min(12, len(w) - 1)
        while i + 1 < len(w) and len(w[i]) == 2 and i % 1 == 0 and any(F(q) is None or F(w[i]) - F(q) > 40 for q in [(w[i][0] + a, w[i][1] + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))] if 0 <= q[0] < g['W'] and 0 <= q[1] < g['H']) and i < len(w) - 2 and abs(F(w[i + 1]) - F(w[i])) < 40: i += 1
        s.put(w[i]); s.help('placed past an obstacle', why, k, 'from', p, 'to', s.pos()); return True
    def lock_at(s, g, x, z): return next((l for l in g['locks'] if abs(l['x'] - x) + abs(l['z'] - z) <= 1), None)
    def sheathe(s):
        """Puts the weapon away: doors and chests answer only then."""
        for _ in range(4):
            if not s.battle(): return True
            s.g.press('cross', vsyncs=3, settle=60)
        return not s.battle()
    def battle(s): return bool(s.g.call('battle_state')['actors'][0].get('actor', {}).get('weaponDrawn'))
    def leg(s, w):
        """The way as far as the next lift, and that ride: (lift, from, to, where to step off)."""
        k = next((i for i, n in enumerate(w) if len(n) == 3), None) if w else None
        j = next((i for i in range(1, len(w)) if len(w[i]) == 2 and len(w[i - 1]) == 2 and abs(w[i][0] - w[i - 1][0]) + abs(w[i][1] - w[i - 1][1]) > 2), None) if w else None
        if j is not None and (k is None or j < k): return w[:j], ('gap', w[j - 1], w[j], None)
        if k is None: return w, None
        e = k
        while len(w[e]) == 3: e += 1
        return w[:k], (w[k][1], w[k][2], w[e - 1][2], w[e])
    def ride(s, r):
        if r[0] == 'gap': return s.gap(r[1], r[2])
        i, a, b, off = r; L = [l for l in s.lifts() if not l['hidden']][i]; A, B = L['stops'][a], L['stops'][b]; there = lambda l, S: abs(l['pos'][0] - S[0]) + abs(l['pos'][1] - S[1]) + abs(l['pos'][2] - S[2]) < 12; now = lambda: [l for l in s.lifts() if not l['hidden']][i]; k = s.where()
        s.sheathe(); gone = False
        for _ in range(900):
            l = now(); gone = gone or not there(l, A)
            if there(l, A) and (gone or l['ticks'] < 12): break
            s.g.run(4)
        else: s.say('the lift does not come', A); return False
        for _ in range(24):
            p = s.pos()
            if s.where() != k or not p: return False
            if abs(p[0] - A[0]) < 40 and abs(p[2] - A[2]) < 40: break
            s.steer(A[0] - p[0], A[2] - p[2], 3)
        s.g.run(4); p = s.pos()
        if not p or abs(p[1] - now()['pos'][1]) > 24: s.say('missed the lift', p, now()['pos']); return False
        for _ in range(900):
            l = now(); p = s.pos()
            if not p or abs(p[1] - l['pos'][1]) > 40: s.say('fell off the lift', p); return False
            if there(l, B): break
            s.g.run(4)
        for _ in range(30):
            p = s.pos()
            if s.where() != k or not p or s.busy(): return True
            dx, dz = off[0] * 32 + 16 - p[0], off[1] * 32 + 16 - p[2]
            if abs(dx) + abs(dz) < 40: break
            s.steer(dx, dz, 3)
        s.say('rode the lift', A, '->', B, 'now at', s.pos()); return True
    def hop(s, A, y):
        """A running jump that comes down on a single tile about one tile higher (a lift): he takes off 200 units before its middle."""
        g = s.geo(); p = s.pos(); F = lambda X, Z: g['fl'][int(Z) // 32 * g['W'] + int(X) // 32] if 0 <= X // 32 < g['W'] and 0 <= Z // 32 < g['H'] else None; k = s.where(); s.hops = getattr(s, 'hops', 0) + 1
        way = [(dx, dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if all(F(A[0] - dx * r, A[1] - dz * r) is not None and abs(F(A[0] - dx * r, A[1] - dz * r) - p[1]) < 30 for r in (90, 150, 200, 260, 330))]
        if not way: s.leap_to(A[0] - p[0], A[1] - p[2], y); return
        dx, dz = sorted(way, key=lambda d: abs(A[0] - d[0] * 330 - p[0]) + abs(A[1] - d[1] * 330 - p[2]))[(s.hops // 3) % len(way)]
        s.free(); s.sheathe()
        for _ in range(60):
            p = s.pos(); X, Z = A[0] - dx * 330 - p[0], A[1] - dz * 330 - p[2]
            if abs(X) + abs(Z) < 14: break
            s.steer(X, Z, 2)
        for _ in range(60):
            p = s.pos(); r = (A[0] - p[0]) * dx + (A[1] - p[2]) * dz
            if r <= (212 - 8 * (s.hops % 3) if s.pos()[1] - y < 140 else 104 - 6 * (s.hops % 3)): break
            s.steer(dx, dz, 1)
        s.steer(dx, dz, 3, ['square'])
        for _ in range(60):
            p = s.pos()
            if not p or s.where() != k: return
            r = (A[0] - p[0]) * dx + (A[1] - p[2]) * dz
            if r < 12 or r < 50 and p[1] <= y + 4: break
            s.steer(dx, dz, 1)
        for _ in range(20):
            s.g.run(3); q = s.pos()
            if q == p: break
            p = q
    def lift_out(s, x, z):
        """A lift that leaves the room: onto it, and stand still."""
        k = s.where(); g = s.geo(); on = [l for l in s.lifts() if not l['hidden']]      # (the door's own tile counts for nothing with a lift: the lift may stand elsewhere)
        if on and not any((l['stops'][0][0] // T, l['stops'][0][2] // T) == (x, z) for l in on): x, z = on[0]['stops'][0][0] // T, on[0]['stops'][0][2] // T
        A = (x * T + 64, z * T + 64); near = [(x + i, z + j) for i, j in ((0, -1), (-1, 0), (1, 0), (0, 1)) if 0 <= x + i < g['w'] and 0 <= z + j < g['h'] and g['fl'][((z + j) * 4 + 2) * g['W'] + (x + i) * 4 + 2] is not None]
        r = s.walk(near)
        if r != 'there': return r
        s.sheathe()
        for t in range(40):
            l = next((l for l in s.lifts() if not l['hidden'] and abs(l['pos'][0] - A[0]) < 40 and abs(l['pos'][2] - A[1]) < 40), None); p = s.pos()
            if not l and t == 0 and not any(not q['hidden'] for q in s.lifts()): return 'lift is off'
            if s.where() != k or not p or s.busy(): return 'room'
            if l and abs(p[1] - l['pos'][1]) < 20 and abs(p[0] - A[0]) < 70 and abs(p[2] - A[1]) < 70:
                for _ in range(200):
                    s.g.run(10)
                    if s.where() != k or s.busy() or not s.pos(): s.say('left by the lift'); return 'room'
                return 'late'
            dx, dz = A[0] - p[0], A[1] - p[2]
            S = l and next((S for S in l['stops'] if -20 <= p[1] - S[1] < 330), None)
            if S and l['stops'][0][1] != l['stops'][-1][1] and (abs(l['pos'][1] - S[1]) > 8 or l['ticks'] > 20 and l['wait']):        # it comes and goes: when it stands at the stop he can reach
                g_ = [(x + i, z + j) for i, j in ((0, -1), (-1, 0), (1, 0), (0, 1))]
                if abs(dx) < 100 and abs(dz) < 100: s.steer(-dx or 1, -dz, 12)                # not under it
                for _ in range(900):
                    l = next((l for l in s.lifts() if not l['hidden'] and abs(l['pos'][0] - A[0]) < 40 and abs(l['pos'][2] - A[1]) < 40), None)
                    if not l or abs(l['pos'][1] - S[1]) < 8 and (l['ticks'] < 8 or not l['wait']): break
                    s.g.run(3)
                p = s.pos(); dx, dz = A[0] - p[0], A[1] - p[2]
                if not l: continue
            if l and -10 < p[1] - l['pos'][1] < 40 or not l: s.steer(dx, dz, 6)
            elif p[1] - l['pos'][1] < 260: s.hop(A, l['pos'][1])
            elif p[1] - l['pos'][1] < 330: s.leap_to(dx, dz, l['pos'][1])
            elif t < 8 or l['stops'][0][1] != l['stops'][-1][1] and any(-20 <= p[1] - S[1] < 330 for S in l['stops']): s.g.run(20)
            else:                                                  # too high to jump to: a player stacks crates
                for a, v in zip('xyz', (A[0], l['pos'][1] - 4, A[1])): s.place(a, v)
                s.g.run(20); s.help('set on a lift that stands too high for a jump', k, 'from', p, 'to', s.pos())
        return 'late'
    def gap(s, a, b):
        """A running jump from quarter a to quarter b."""
        s.free(); s.sheathe(); dx = (b[0] > a[0]) - (b[0] < a[0]); dz = (b[1] > a[1]) - (b[1] < a[1]); k = s.where(); g = s.geo(); F = lambda x, z: g['fl'][z * g['W'] + x] if 0 <= x < g['W'] and 0 <= z < g['H'] else None
        ya = F(*a); back = 1
        while back < 7 and F(a[0] - dx * (back + 1), a[1] - dz * (back + 1)) is not None and abs(F(a[0] - dx * (back + 1), a[1] - dz * (back + 1)) - ya) < 40: back += 1
        X, Z = (a[0] - dx * back) * 32 + 16, (a[1] - dz * back) * 32 + 16
        for _ in range(40):                                    # the run-up's start, in line with the jump
            p = s.pos()
            if not p or s.where() != k: return False
            if abs(p[0] - X) + abs(p[2] - Z) < 14: break
            s.steer(X - p[0], Z - p[2], 2)
        edge = (a[0] * 32 + 16 + dx * 8, a[1] * 32 + 16 + dz * 8)
        for _ in range(60):
            p = s.pos()
            if not p or s.where() != k: return False
            if (edge[0] - p[0]) * dx + (edge[1] - p[2]) * dz <= 18: break
            s.steer(dx, dz, 1)
        s.steer(dx, dz, 3, ['square']); same = 0; last = None; yb = F(*b)
        for _ in range(90):
            s.steer(dx, dz, 2); p = s.pos()
            if not p or s.where() != k or s.busy(): return True
            if abs(p[1] - yb) < 8 and (p[0] // 32 - b[0]) * dx + (p[2] // 32 - b[1]) * dz >= 0: break
            same = same + 1 if p == last else 0; last = p
            if same > 14: break
        p = s.pos(); ok = bool(p) and abs(p[1] - yb) < 60
        if not ok: s.bad[k][('gap', a, b)] = s.bad[k].get(('gap', a, b), 0) + 1
        s.note('gap', k, a, '->', b, 'ok' if ok else 'missed', p); s.gapped = getattr(s, 'gapped', [0, 0]); s.gapped[0 if ok else 1] += 1; return ok
    def walk(s, goals, limit=900, stop=None):
        """'there' | 'room' | 'scene' | 'nopath' | 'stuck' | what stop() says. goals: tiles"""
        goals = [goals] if isinstance(goals, tuple) else list(goals); k = s.where(); g = s.geo(); w = s.path(goals, g); fails = still = 0; last = None; opened = 0
        if not w: return 'nopath'
        w, lift = s.leg(w); s.free(); i = 0; n = 0
        if not getattr(s, 'hurry', 0) and s.battle() and not s.foes(): s.sheathe()      # (a jump needs free hands; not in a hurry to a closing door)
        s.hurry = 0
        while n < limit:
            n += 1
            if s.where() != k: return 'room'
            if s.busy():
                p = s.st()['player']
                if last and p and p['y'] > last[1] + 150 and s.u('vs_battle_screenTransitionStep') == 1:      # off an edge into a pit: the game sets him back at the door
                    s.advance(); s.falls = getattr(s, 'falls', 0) + 1; s.say('fell into a pit in', k, 'at', last)
                    g = s.geo(); kinds = {g['s3'][(q[1] >> 2) * g['w'] + (q[0] >> 2)] & 15 for q in w[i:i + 6] if len(q) == 2}; s.pits = getattr(s, 'pits', {}); s.pits.setdefault(k, set()).update({15} & kinds)
                    return 'stuck' if s.where() == k else 'room'
                return 'scene'
            if lift:
                p = s.pos()
                if p and (not w or abs(w[-1][0] - p[0] // 32) + abs(w[-1][1] - p[2] // 32) <= 1):
                    if not s.ride(lift): fails += 1
                    if s.where() != k: return 'room'
                    if fails > 5: return 'stuck'
                    g = s.geo(); w, lift = s.leg(s.path(goals, g)); i = 0; still = 0
                    if not w and not lift: return 'nopath'
                    continue
            r = stop and stop()
            if r: return r
            p = s.pos()
            if not p: s.g.run(10); continue
            c = (p[0] // 32, p[2] // 32)
            if (p[0] // T, p[2] // T) in goals: return 'there'
            j = min(range(len(w)), key=lambda q: (w[q][0] - c[0]) ** 2 + (w[q][1] - c[1]) ** 2 + abs(q - i) * .05)
            if (w[j][0] - c[0]) ** 2 + (w[j][1] - c[1]) ** 2 > 20: w2 = s.path(goals, g); w, lift = s.leg(w2) if w2 else (w, lift); i = 0; fails += 1; n += 10; continue
            i = j; t = w[min(i + 2, len(w) - 1)]; dx, dz = t[0] * 32 + 16 - p[0], t[1] * 32 + 16 - p[2]
            F = lambda q: g['fl'][q[1] * g['W'] + q[0]]; ahead = [F(q) for q in w[i:i + 4]]; up = (p[1] - min(x for x in ahead if x is not None)) if any(x is not None for x in ahead) else 0
            still = still + 1 if last and abs(last[0] - p[0]) + abs(last[2] - p[2]) + abs(last[1] - p[1]) < 3 else 0; last = p
            if up > s.climb and still >= 1: s.leap_to(dx, dz, p[1] - up)
            else: s.steer(dx, dz, 5 if len(w) - i > 4 else 3)
            if still in (4, 12):
                l = s.lock_at(g, c[0] >> 2, c[1] >> 2) or s.lock_at(g, t[0] >> 2, t[1] >> 2)
                if l and not l['open']: r = s.door_open(l, dx, dz); opened += 1; g = s.geo(); w2 = s.path(goals, g); w, lift = s.leg(w2) if w2 else (w, lift); still = 0; i = 0
                if l and not l['open'] and (r != 'open' or opened > 6): return r if r != 'open' else 'stuck'
            if still == 10: s.leap_to(dx, dz, p[1] - 128)
            if still > 20:
                q = w[min(i + 1, len(w) - 1)]; s.bad[k][(q[0] >> 1, q[1] >> 1)] = s.bad[k].get((q[0] >> 1, q[1] >> 1), 0) + 150; fails += 1; still = 0; s.note('blocked', k, 'at', p, 'towards', (t[0] / 4, t[1] / 4), 'up', up); g = s.geo(); w, lift = s.leg(s.path(goals, g)); i = 0
                if not w: return 'nopath'
            if fails > 8: return 'stuck'
        return 'late'
    def leap_to(s, dx, dz, top):
        """A jump against a crate or a ledge; the direction is held while he hangs and pulls himself up."""
        s.sheathe(); s.steer(dx, dz, 4); s.steer(dx, dz, 4, ['square']); same = 0; last = None
        for _ in range(60):
            s.steer(dx, dz, 3); p = s.pos()
            if not p or s.busy(): return
            if p[1] <= top + 6 and last and last[1] == p[1]: s.steer(dx, dz, 3); return
            same = same + 1 if p == last else 0; last = p
            if same > 16: return
    def chest(s):
        """Opens the room's chest and takes what fits. None when there is none."""
        q = s.rd(NM['vs_battle_roomData'], 104 + 24 * 8); a = int.from_bytes(q[104 + 8 * 18:112 + 8 * 18], 'little'); n = int.from_bytes(q[4 + 4 * 18:8 + 4 * 18], 'little')
        if not a or not n: return None
        x, z, layer, lid, is_open, _, lock, _, done, face = struct.unpack('<10h', s.rd(a, 20)); is_open = is_open or s.flag(done + 0x3C0); side = [(x, z + 1), (x + 1, z), (x, z - 1), (x - 1, z)][face & 3]; k = s.where(); s.say('chest at', (x, z), 'open' if is_open else 'closed')
        if is_open: return True
        if done >= 64: return 'container'                          # (the storage container: opens its own menu, never counts as opened)
        if lock == 2 and not s.flag(done + 0x3C0): s.say('   sealed by magic: the spell Unlock is needed'); return 'sealed by magic'
        r = s.walk([side])
        if r in ('nopath', 'stuck', 'late'): s.over_it([side], 'chest ' + r)
        for t in range(6):
            p = s.pos(); M = lambda: s.u('vs_battle_execMode')
            if s.where() != k or not p: return False
            if M() != 9: s.free(); s.sheathe()
            for _ in range(12):                              # in the middle of the tile before it
                p = s.pos(); dx, dz = side[0] * T + 64 - p[0], side[1] * T + 64 - p[2]
                if M() == 9 or abs(dx) + abs(dz) < 24: break
                s.steer(dx, dz, 2)
            if M() != 9: s.place('facing', [0, 1024, 2048, 3072][face & 3]); s.g.run(4); s.g.press('cross', vsyncs=3, settle=40)
            for n in range(40):
                if M() != 9: break
                s.g.press('square', vsyncs=4, settle=40)
                if M() == 9 and n % 6 == 5: [s.g.press(q, vsyncs=4, settle=50) for q in ('cross',) * (1 + n // 6 % 2) + ('up', 'circle')]
            if s.flag(done + 0x3C0): break
        s.free(); ok = s.flag(done + 0x3C0); s.say('chest open' if ok else f'chest not opened, lock {lock}', '' if ok or lock <= 0 else 'key held' if s.flag(lock + 0x1B6) else 'no key'); return bool(ok) or f'not opened, lock {lock}'
    def door_open(s, l, dx, dz):
        s.sheathe(); k0 = s.where(); s.steer(dx, dz, 8)
        if l['state'] in (1, 3):
            f = l['key'] + 0x1B6
            if not s.flag(f): return f'locked {l["key"]}'
        if l['state'] == 2: return 'sealed'
        s.pulse('cross', 50)
        for t in range(20):
            if s.i(l['at'] + 14, 2) or s.where() != k0 or s.busy(): break
            if t in (6, 12): s.steer(dx, dz, 6); s.pulse('cross', 20)
            s.g.run(6)
        s.g.run(30); return 'open'
    # ---- the end of the game
    def finale(s, secs=None):
        """From the last fight to the title screen: the last form, the epilogue, the staff roll. True when the title is back."""
        secs = secs or (2400 if s.look else 600)                  # (with the picture on everything takes about four times as long)
        t0 = time.time(); old = None; seen = len(P.log_tail(s.g, 40000000)); title = False
        while time.time() - t0 < secs:
            q = s.st(); w = (q['zone'], q['room'], s.step())
            if w != old:
                t = P.log_tail(s.g, 40000000); new = t[seen:]; seen = len(t); title = title or 'TITLE MENU READY' in new; s.say('ending', *w, 'staff roll' if 'ENDING/ENDING.PRG' in new else '', 'TITLE SCREEN' if 'TITLE MENU READY' in new else ''); old = w
                if title: return True
            if q.get('game_over'): raise Stuck('Game Over')
            if q['player'] and not s.busy() and s.foes(): s.fight(limit=60); s.free()
            elif s.busy(): s.pulse()
            else: s.pulse('circle', 40)
        return False
    # ---- fighting
    def fight(s, limit=240, reach=170):
        """Real button presses: weapon out, the targeting sphere, a limb, the blow. True when nobody is left."""
        a = s.foes(); 
        if not a: return True
        s.say('fight', [(q.get('id'), q.get('currentHP')) for q in a], 'in', s.where()); k = s.where(); s.strong(); idle = still = 0; r = was = None; miss = {}; far = not s.geo()['things']      # (from afar only where no crate can be hit: a blow destroys crates)
        s.free()
        for n in range(limit):
            if s.where() != k or s.busy(): return 'scene'
            if still > 2: s.free()
            f = {q['id']: q['currentHP'] for q in s.foes()}
            if not f: s.say('won after', n, 'turns'); s.free(); return True
            main = {k for k, v in f.items() if v > 5} or set(f)               # (things with next to no HP beside a real foe come back or are part of it)
            q = s.st(); p = q['player']; near = [e for e in q['actors'] if e['slot'] in main]
            if not near or not p: s.g.run(20); continue
            if n % 4 == 0: s.strong()
            if getattr(s, 'weaken', 0) and n % 4 == 0:                          # (rooms are looked at here, not fights won: a foe that shrugs off the weapon held a run up for ten minutes)
                for i in main:
                    x = s.u(s.u(NM['vs_battle_actors'] + 8 * i, 8) + 64, 8)
                    if x and s.i(x + 24, 2) > 10: s.g.write(x + 24, struct.pack("<h", 10)); s.help("foe", i, "left with 10 HP") if not n else None
            e = min(near, key=lambda e: math.hypot(e['x'] - p['x'], e['z'] - p['z']) + 400 * miss.get(e['slot'], 0)); d = math.hypot(e['x'] - p['x'], e['z'] - p['z'])
            still = still + 1 if was and abs(was[0] - p['x']) + abs(was[1] - p['z']) < 4 else 0; was = (p['x'], p['z'])
            if d > reach and not (still > 3 and d < 900 and far):
                if idle % 4 == 0 or not r:
                    s.gaps = False; r = s.path([(e['x'] // T, e['z'] // T)]); s.gaps = True
                    if not r: miss[e['slot']] = miss.get(e['slot'], 0) + 1; idle += 9
                m = r[min(3 + 2 * (idle % 4), len(r) - 1)] if r and len(r) > 1 else None
                s.steer(*((m[0] * 32 + 16 - p['x'], m[1] * 32 + 16 - p['z']) if m else (e['x'] - p['x'], e['z'] - p['z'])), 8); idle += 1
                if idle > 60: return False
                continue
            s.pulse('circle', 30); s.pulse('circle', 80); g = {q['id']: q['currentHP'] for q in s.foes()}; still = 0
            if g.get(e['slot'], 0) >= f[e['slot']]:
                miss[e['slot']] = miss.get(e['slot'], 0) + 1; s.steer(e['x'] - p['x'], e['z'] - p['z'], 10)
                if miss[e['slot']] % 5 == 0: s.say('no hit', miss[e['slot']], 'foe', e['slot'], 'distance', round(d), 'heights', e['y'], p['y'])
                if sum(miss.values()) > (7 if getattr(s, "weaken", 0) else 24): return False
            else: miss[e['slot']] = 0; idle = 0
            continue
            idle = 0; s.pulse('circle', 30); s.pulse('circle', 80)
        return False
