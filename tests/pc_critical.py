"""What a hit costs, moment by moment: Ashley strikes the Bat of room 9/3 with RISK 0 (hardly ever critical) or 1000 (always), and every few ticks after the blow the picture's cost is read (passes, barriers, graphics and processor time).
usage: pc_critical.py CARD PORT RISK [STEP]   (the Deck's settings; pictures of the dearest moments in game/PC-tests/crit_RISK)"""
import sys, struct, pathlib, time, math, json; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
T = time.time(); port, risk, step = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 6; R = pathlib.Path(__file__).resolve().parents[1]; O = P.OUTDIR / f'crit_{risk}'; D = O / 'pd/enhanced.look'; D.mkdir(parents=True, exist_ok=True); [f.unlink() for f in O.glob('*.ppm')]
(D / 'settings.json').write_text(json.dumps({'look': 'remastered', 'quality': 'handheld'})); (O / 's.cfg').write_text((R / 'pc/defaults/handheld.cfg').read_text())
g = P.start(f'critrun{port}', card=sys.argv[1], port=port, fast=True, wait=120, window='1280x800', env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_PERF': '1', 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None}); g.sock.settimeout(100)
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}
rd = lambda f, a: struct.unpack('<' + f, bytes(g.read(a, struct.calcsize(f))))[0]; wr = lambda f, a, v: g.write(a, struct.pack('<' + f, v)); actor = lambda s: rd('Q', NM['vs_battle_actors'] + 8 * s); stats = lambda s: rd('Q', actor(s) + 64); mode = lambda: rd('i', NM['vs_battle_execMode'])
try:
    g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(500); g.call('room_goto', zone=9, room=3, enemies=True, cell=[2, 0, 14, 0]); g.run(700); foe = min(a['slot'] for a in g.state()['actors'] if a['slot']); A = rd('Q', NM['vs_battle_actionState']); who = lambda: rd('B', A + 2132 + 2124 * (rd('I', A) & 3) + 4)
    def close():
        for _ in range(60):
            st = g.state(); me = st['player']; e = next(a for a in st['actors'] if a['slot'] == foe); dx, dz = e['x'] - me['x'], e['z'] - me['z']
            if math.hypot(dx, dz) < 170: return
            yaw = rd('i', NM['vs_battle_cameraCurrentSpherical']); DIR = {0: ['down'], 0x800: ['up'], 0x400: ['left'], 0xC00: ['right'], 0x200: ['down', 'left'], 0xE00: ['down', 'right'], 0x600: ['up', 'left'], 0xA00: ['up', 'right']}
            g.hold(DIR[max(DIR, key=lambda d: -math.sin((d + yaw + 0x800) * math.pi / 2048) * dx - math.cos((d + yaw + 0x800) * math.pi / 2048) * dz)], 10)
    if not rd('I', actor(0) + 36) & 1: g.press('circle', vsyncs=4, settle=60)
    began = False; print(f'{time.time() - T:.0f}s in the room, foe', foe, 'mode', mode(), flush=True)
    for blow in range(12):
        for attempt in range(20):
            for _ in range(40):
                if mode() == 0: break
                g.run(10)
            wr('h', stats(0) + 24, 300); wr('h', stats(foe) + 24, 900); wr('H', stats(0) + 32, risk); close(); g.call('input', buttons=['circle'], vsyncs=3); g.run(12)
            for k in range(24):
                if mode() == 1 and k in (2, 8, 14): g.call('input', buttons=['circle'], vsyncs=3)
                if mode() == 2 and who() == 0: began = True; break
                g.run(4)
            pass
            if began: break
            if mode() == 1: g.press('cross', vsyncs=3, settle=20)
        hp = rd('h', stats(foe) + 24); rows = []; hit = None; crit = 0; began = False
        for k in range(34):
            g.call('perf', reset=True); g.run(step); d = g.call('perf'); C = d.get('cpu_counts', {}); S = d.get('sections', {}); now = rd('h', stats(foe) + 24); crit |= rd('i', NM['vs_battle_criticalHitOccurred'])
            if hit is None and now != hp: hit = k; damage = hp - now
            rows.append((k * step, C.get('barriers', 0), C.get('passes', 0), sum(S.values()), d.get('cpu_sections', {}).get('present', 0)))
            if risk and k % 2 == 0: g.call('present_dump', path=str((O / f'{k * step:04}.ppm').resolve()))
        print(f'{time.time() - T:.0f}s blow', blow, 'damage', damage if hit is not None else 'missed', 'critical', crit, flush=True)
        if hit is not None and (crit or not risk): break
    print('ticks:barriers/passes/graphics-ms/present-cpu-ms'); print(' '.join(f'{t}:{b:.0f}/{p:.0f}/{s:.1f}/{c:.1f}' for t, b, p, s, c in rows))
except Exception as x: import traceback; traceback.print_exc(); print(P.log_tail(g, 500))
finally: P.finish(g)
