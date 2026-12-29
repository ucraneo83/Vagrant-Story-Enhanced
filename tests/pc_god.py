"""God mode (the testing option under System > Accessibility): the same dangers with it off and on. A foe's blows, the last HP, poison, a fall into a pit; and on
recorded battles a Break Art's price. Off, each must hurt or kill as in the game: otherwise this test shows nothing. usage: pc_god.py CARD PORT CASES_DIR 0|1 (off, on)"""
import sys, struct, pathlib, time, math; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
V = int(sys.argv[4]); T = time.time(); g = P.start(f'god{V}', card=sys.argv[1], port=int(sys.argv[2]), fast=True, env={'ROOD_SCALE': '1', 'ROOD_RENDERER': 'null'}); g.sock.settimeout(60); bad = 0
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}
rd = lambda f, a: struct.unpack('<' + f, bytes(g.read(a, struct.calcsize(f))))[0]; wr = lambda f, a, v: g.write(a, struct.pack('<' + f, v)); stats = lambda s: rd('Q', rd('Q', NM['vs_battle_actors'] + 8 * s) + 64)
hp = lambda v=None: rd('h', stats(0) + 24) if v is None else wr('h', stats(0) + 24, v); over = lambda: bool(g.state().get('game_over')); STATUSES, TIMERS = 0x948, 0x94C
def check(what, off, on):
    """off / on: what must be true with the option off / on"""
    global bad; ok = bool(on if V else off); bad += not ok; print(f'{time.time() - T:.0f}s', what, 'ok' if ok else 'WRONG', flush=True)
def steer(dx, dz):
    yaw = rd('i', NM['vs_battle_cameraCurrentSpherical']); DIR = {0: ['down'], 0x800: ['up'], 0x400: ['left'], 0xC00: ['right'], 0x200: ['down', 'left'], 0xE00: ['down', 'right'], 0x600: ['up', 'left'], 0xA00: ['up', 'right']}
    g.hold(DIR[max(DIR, key=lambda d: -math.sin((d + yaw + 0x800) * math.pi / 2048) * dx - math.cos((d + yaw + 0x800) * math.pi / 2048) * dz)], 10)
def blows(start, seconds):
    """Stands beside a foe with `start` HP; returns the lowest HP seen, the foe's actions, Game Over."""
    foe = min((a for a in g.state()['actors'] if a['slot']), key=lambda a: math.hypot(a['x'] - g.state()['player']['x'], a['z'] - g.state()['player']['z']))['slot']; D = rd('Q', NM['vs_battle_actionState']); low, acts, was = start, 0, False; hp(start)
    for _ in range(int(seconds * 6)):
        if over(): return 0, acts, True
        p = g.state()['player']; e = next((a for a in g.state()['actors'] if a['slot'] == foe), None)
        if p and e and rd('i', NM['vs_battle_execMode']) == 0 and math.hypot(e['x'] - p['x'], e['z'] - p['z']) > 150:
            steer(e['x'] - p['x'], e['z'] - p['z'])
        else: g.run(10)
        act = rd('i', NM['vs_battle_execMode']) == 2 and rd('B', D + 2132 + 2124 * (rd('I', D) & 3) + 4) != 0; acts += act and not was; was = act; low = min(low, hp())
        if acts >= 6 and not act: break
    return low, acts, over()
def room(z, r, **k): g.call('room_goto', zone=z, room=r, **k); g.run(700)
try:
    print('at start', rd('i', NM['pc_enh_god'])); bad += rd('i', NM['pc_enh_god']) != 0; g.wait_title(timeout=100); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(500); room(9, 3, enemies=True, cell=[2, 0, 14, 0]); wr('i', NM['pc_enh_god'], V)
    # a Break Art's price: every recorded price of Ashley's, all else as in the game
    paid = other = 0
    for f in sorted(pathlib.Path(sys.argv[3]).glob('*.in')):
        o = f.with_suffix(f'.god{V}'); g.call('enh_probe', **{'in': str(f), 'out': str(o)}); got, want, raw = o.read_bytes(), f.with_suffix('.want').read_bytes(), f.read_bytes(); o.unlink()
        for i in range(len(want) // 112):
            a, b = (list(struct.unpack_from('<14i', x, i * 112 + 56)) for x in (got, want)); paid += a[2] != b[2]; a[2] = b[2]; other += a != b
    print('recorded battles: HP not paid', paid, 'other differences', other); check('Break Arts cost no HP, nothing else changes', paid == 0 and other == 0, paid > 0 and other == 0)
    # poison: two pulses
    hp(100); wr('I', stats(0) + STATUSES, rd('I', stats(0) + STATUSES) | 0x4000); wr('B', stats(0) + TIMERS + 5, 1); low = 100
    for _ in range(30): g.run(20); low = min(low, hp())
    check(f'poison: 100 HP, lowest {low}', low < 100, low == 100); wr('I', stats(0) + STATUSES, 0); g.run(60)
    low, acts, dead = blows(300, 60); check(f'blows: 300 HP, lowest {low}, {acts} actions of foes', acts and low < 300, acts >= 3 and low == 300)
    # a pit, with much HP and with little: he walks off the edge in room 23/1
    for start in (100, 15):
        if over(): break
        room(23, 1, enemies=False)
        for _ in range(40):
            if (g.state()['zone'], g.state()['room']) == (23, 1) and not rd('i', NM['vs_battle_screenTransitionStep']): break
            g.run(100)
        for _ in range(4):
            if not rd('I', rd('Q', NM['vs_battle_actors']) + 36) & 1: break
            g.press('cross', vsyncs=3, settle=60)
        for a, v in zip('xyz', (560, -516, 1232)): g.call('field', path=f'vs_actors_actorRecords[0]->instance.position.v{a}', value=v)
        g.run(30); door = None; hp(start)
        for _ in range(60):
            steer(-1, 0)
            if over() or rd('i', NM['vs_battle_screenTransitionStep']) >= 3: door = g.state()['player']; break
        g.run(60); now = hp(); back = bool(door) and door['y'] < 0
        check(f'a fall with {start} HP: now {now}, back at the door {back}, Game Over {over()}', 80 <= now <= 82 and back if start == 100 else over(), start <= now <= start + 2 and back and not over())
    if V:
        room(9, 3, enemies=True, cell=[2, 0, 14, 0]); low, acts, dead = blows(1, 60); check(f'one HP left: lowest {low}, {acts} actions of foes, Game Over {dead}', dead, acts >= 3 and low == 1 and not dead)
    print('all as expected' if not bad else f'{bad} WRONG')
except Exception as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 600))
P.finish(g)
