"""What particle effects cost, moment by moment, with a setting on and off: Ashley casts spells on himself (all spells unlocked) and every few ticks the picture's cost is read: passes, waits (barriers), graphics time.
usage: pc_effects.py CARD PORT KEY=VALUE [KEY=VALUE ...] [spells=Heal,Herakles] [pics]   (the Deck's settings; one line a spell: mean and worst)"""
import sys, struct, pathlib, time, json; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
T = time.time(); port = int(sys.argv[2]); args = dict(a.split('=') for a in sys.argv[3:] if '=' in a); spells = args.pop('spells', 'Heal,Herakles,Enlighten,Magic Ward').split(','); pics = 'pics' in sys.argv; R = pathlib.Path(__file__).resolve().parents[1]; O = P.OUTDIR / f'eff{port}'; D = O / 'pd/enhanced.look'; D.mkdir(parents=True, exist_ok=True); [f.unlink() for f in O.glob('*.ppm')]
(D / 'settings.json').write_text(json.dumps({'look': 'remastered', 'quality': 'handheld'})); (O / 's.cfg').write_text((R / 'pc/defaults/handheld.cfg').read_text())
g = P.start(f'effrun{port}', card=sys.argv[1], port=port, fast=True, wait=120, window='1280x800', env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_PERF': '1', 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None}); g.sock.settimeout(100)
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; rd = lambda f, a: struct.unpack('<' + f, bytes(g.read(a, struct.calcsize(f))))[0]; wr = lambda f, a, v: g.write(a, struct.pack('<' + f, v)); stats = lambda: rd('Q', rd('Q', NM['vs_battle_actors']) + 64)
def cost(k):
    g.call('perf', reset=True); g.run(k); d = g.call('perf'); C, S = d.get('cpu_counts', {}), d.get('sections', {}); return C.get('passes', 0), C.get('barriers', 0), sum(S.values()), S, d.get('cpu_sections', {}), C, d.get('cpu_max', {})
ui = lambda: g.call('ui_menu') or {}; press = lambda b, s=20: g.press(b, vsyncs=2, settle=s)
try:
    g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); A = NM['vs_main_actions']; B = bytes(g.read(A, 256 * 52)); [g.write(A + i * 52 + 13, bytes([B[i * 52 + 13] | 128])) for i in range(256) if any(B[i * 52 + 28:i * 52 + 34])]
    for k, v in args.items(): g.call('settings', apply=f'{k} {v}')
    g.run(30); base = cost(20); print('quiet', [round(x, 1) for x in base[:3]], args)
    for want in spells:
        wr('h', stats() + 28, 200); wr('h', stats() + 30, 200); g.press('triangle', vsyncs=2, settle=50)
        for _ in range(9):
            if ui().get('tab') == 'magick': break
            press('r1')
        found = False; M = ui().get('magick') or {}; school = next((q for q in M.get('schools', []) if any(x['name'] == want for x in q['spells'])), None)
        if school:
            k = [x['name'] for x in school['spells']].index(want); found = True
            for _ in range(6):
                if ui()['magick']['sub'] == school['id']: break
                press('r2')
            while ui()['magick']['cursor'] != k: press('down', 4)
        if not found: print('no such spell', want, json.dumps(ui().get('magick'))[:300]); press('triangle', 40); continue
        press('circle', 40); press('circle', 2); rows = []; n = 0
        for t in range(90):
            c = cost(3); rows.append(c); n += 1
            if pics and t % 6 == 0: g.call('present_dump', path=str((O / f'{want}_{t * 3:03}.ppm').resolve()))
            if t > 30 and all(r[0] <= base[0] + 3 for r in rows[-12:]) and any(r[0] > base[0] + 6 for r in rows): break
        busy = [r for r in rows if r[0] > base[0] + 4] or rows; top = max(busy, key=lambda r: r[2]); mean = [sum(r[i] for r in busy) / len(busy) for i in range(3)]
        print(' '.join(f'{r[0]:.0f}/{r[1]:.0f}/{r[2]:.1f}' for r in rows)) if 'series' in sys.argv else None; print(f'{time.time() - T:.0f}s {want:12} busy {len(busy) * 3:3} ticks  mean passes {mean[0]:.0f} waits {mean[1]:.0f} graphics {mean[2]:.1f} ms   worst passes {max(r[0] for r in busy):.0f} waits {max(r[1] for r in busy):.0f} graphics {top[2]:.1f} ms', {k: round(v, 1) for k, v in sorted(top[3].items(), key=lambda x: -x[1])[:5]}, flush=True); keys = sorted({k for r in busy for k in r[4]}); print('     processor ms, quiet / mean / worst:', {k: (round(base[4].get(k, 0), 1), round(sum(r[4].get(k, 0) for r in busy) / len(busy), 1), round(max(r[4].get(k, 0) for r in busy), 1)) for k in keys if max(r[4].get(k, 0) for r in busy) > .4}); g.run(120)
except Exception as x: import traceback; traceback.print_exc(); print(P.log_tail(g, 500))
finally: P.finish(g)
