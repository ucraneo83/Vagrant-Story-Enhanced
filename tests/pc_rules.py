"""PC version, in play: Phantom Point drain over two minutes, and chain presses at every moment of a real attack, with our changes on and off.
usage: pc_rules.py pp|chain CARD PORT 0|1 (our change off or on) [trace | press moment in ticks after the hit]"""
import sys, struct, pathlib, time, math; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
what, V = sys.argv[1], int(sys.argv[4]); T = time.time(); g = P.start(f'rules_{what}{V}_{sys.argv[3]}', card=sys.argv[2], port=int(sys.argv[3]), fast=True, env={'ROOD_SCALE': '1', 'ROOD_RENDERER': 'null'}); g.sock.settimeout(60)
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}
rd = lambda f, a: struct.unpack('<' + f, bytes(g.read(a, struct.calcsize(f))))[0]; wr = lambda f, a, v: g.write(a, struct.pack('<' + f, v))
actor = lambda s: rd('Q', NM['vs_battle_actors'] + 8 * s); stats = lambda s: rd('Q', actor(s) + 64)
def on(k, v): wr('i', NM['pc_enh_' + k], v)
try:
    g.wait_title(timeout=100); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(500); print(f'{time.time() - T:.0f}s in room', g.state()['room'], 'Ashley at', hex(stats(0)))
    if what == 'pp':
        s = stats(0)
        for v in (V,):
            if not rd('I', actor(0) + 36) & 1: g.press('circle', vsyncs=4, settle=60)
            on('pp_drain', v); wr('i', NM['pc_enh_pp_carry'], 0); wr('H', s + 332, 100); wr('H', s + 688, 90); t0 = rd('i', NM['vs_battle_vitalsTickCounter']); a = g.status()['vsync']; g.run(5400); b = g.status()['vsync']
            print(('original', 'enhanced')[v], 'drawn', rd('I', actor(0) + 36) & 1, 'vsyncs', b - a, 'weapon lost', 100 - rd('H', s + 332), 'shield lost', 90 - rd('H', s + 688))
    else:
        g.call('room_goto', zone=9, room=3, enemies=True, cell=[2, 0, 14, 0]); g.run(700); foe = min(a['slot'] for a in g.state()['actors'] if a['slot']); print('foe', foe, 'normal mode', g.call('state_flag', id=1)); D = rd('Q', NM['vs_battle_actionState'])
        wr('B', NM['vs_main_settings'] + 12, 22); wr('B', NM['vs_main_settings'] + 13, 24)
        def close():
            for _ in range(60):
                st = g.state(); me = st['player']; e = next(a for a in st['actors'] if a['slot'] == foe); dx, dz = e['x'] - me['x'], e['z'] - me['z']
                if math.hypot(dx, dz) < 170: return True
                yaw = rd('i', NM['vs_battle_cameraCurrentSpherical']); DIR = {0: ['down'], 0x800: ['up'], 0x400: ['left'], 0xC00: ['right'], 0x200: ['down', 'left'], 0xE00: ['down', 'right'], 0x600: ['up', 'left'], 0xA00: ['up', 'right']}
                g.hold(DIR[max(DIR, key=lambda d: -math.sin((d + yaw + 0x800) * math.pi / 2048) * dx - math.cos((d + yaw + 0x800) * math.pi / 2048) * dz)], 10)
            return False
        if not rd('I', actor(0) + 36) & 1: g.press('circle', vsyncs=4, settle=60)
        rows = {}; who = lambda: rd('B', D + 2132 + 2124 * (rd('I', D) & 3) + 4); mode = lambda: rd('i', NM['vs_battle_execMode']); st = lambda: struct.unpack('<BBxHH', bytes(g.read(D + 11269, 7)))      # success, tried, timer, window
        for target in [0 if sys.argv[5] == 'trace' else int(sys.argv[5])]:
            on('chain', V); wr('h', stats(foe) + 24, 900); wr('h', stats(0) + 24, 300); wr('H', stats(0) + 32, 0); g.run(4)
            log = []; armed = pressed = began = False
            for attempt in range(25):                    # aim and strike until the action under way is Ashley's
                for _ in range(40):
                    if mode() == 0: break
                    g.run(10)
                def struck(n):
                    for _ in range(n):
                        g.run(1); x = st()
                        if mode() == 2 and who() == 0 and x[2] < x[3] and not x[1]: return True
                wr('h', stats(0) + 24, 300); close(); g.call('input', buttons=['circle'], vsyncs=3); a1 = began = struck(45)
                if not began and mode() == 1: g.call('input', buttons=['circle'], vsyncs=3); began = struck(60)
                if began: break
                if sys.argv[5] == 'trace': s1 = g.state(); print('attempt', attempt, 'modes', a1, mode(), 'actor', who(), [(q['slot'], q['x'], q.get('y'), q['z']) for q in s1['actors']])
                if mode() == 1: g.press('cross', vsyncs=3, settle=20)
            if not began: print('Ashley never struck'); continue
            wr('h', stats(foe) + 24, 900); wr('H', stats(0) + 32, 0)
            for k in range(300):
                g.run(1); ok, tried, tm, w = st(); m = mode()
                if m == 2 and (not log or log[-1][2][:4] != (ok, tried, tm, w)): log.append((k, m, (ok, tried, tm, w, who())))
                if m == 2 and 0 < tm < w and who() == 0: armed = True
                if sys.argv[5] == 'trace': continue
                if armed and not pressed and tm - w >= target - 2: g.call('input', buttons=['circle'], vsyncs=2); pressed = True
                if pressed and tried and len(sys.argv) > 6:          # chained: the same button once more in the next link
                    rows[target] = (tm - 2 - w, ok); q0 = rd('I', D); words = []; again = False
                    def labels():
                        n = rd('i', NM['vs_battle_floatingLabelCount']); p = rd('Q', NM['vs_battle_floatingLabels']); raw = bytes(g.read(p, 24 * min(n, 16))) if n else b''; return [struct.unpack_from('<H', raw, 24 * i + 12)[0] for i in range(min(n, 16)) if struct.unpack_from('<H', raw, 24 * i + 8)[0] == 4]
                    for _ in range(400):
                        g.run(1); y = st(); words += [v for v in labels() if v not in words]
                        if rd('I', D) > q0 and mode() == 2 and who() == 0 and not again and 0 < y[2] - y[3] + 0 <= 6 and y[3]: g.call('input', buttons=['circle'], vsyncs=2); again = True
                    print('chain went on', rd('I', D) > q0, 'pressed again', again, 'words shown (2 = in time, 5 = SAME BUTTON!)', words, 'all as expected' if words[-1:] == [5] or 5 in words else 'WRONG'); break
                if pressed and tried: rows[target] = (tm - 2 - w, ok); break
            if sys.argv[5] == 'trace': print('foe hp', rd('h', stats(foe) + 24)); print(log[:12], '...', log[-6:])
            elif target not in rows: print('no answer for', target, 'armed', armed, log[-3:])
            for _ in range(8): g.run(100); log.append((mode(), st()))
            print('afterwards', log[-8:], 'foe hp', rd('h', stats(foe) + 24), 'Ashley', rd('h', stats(0) + 24))
        print(('original', 'enhanced')[V], 'press after the hit (ticks): accepted', rows)
except Exception as x: import traceback; traceback.print_exc(); print(P.log_tail(g, 700))
P.finish(g)
