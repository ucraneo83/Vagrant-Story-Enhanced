"""The title left alone (tests/pc_opening.py lists its scenes): every picture as the window shows it, from vsync FROM to TO. usage: pc_openfilm.py PORT TAG LOOK FROM-TO ... [KEY=VALUE]   (WINDOW=640x400; SAVE=V,V: snapshots there, game/PC-tests/keep/openV.snap; LOAD=V: starts from one, the same program only) -> game/PC-tests/of_TAG/FROM.NNNN.ppm"""
import sys, pathlib, json, shutil, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port, tag, look = int(sys.argv[1]), sys.argv[2], sys.argv[3]; A = dict(a.split('=') for a in sys.argv[4:] if '=' in a); T = time.time(); win = A.pop('WINDOW', '640x400'); per = int(A.pop('PER', 1)); saves = [int(x) for x in A.pop('SAVE', '').split(',') if x]; load = A.pop('LOAD', None); K = P.OUTDIR / 'keep'; R = pathlib.Path(__file__).resolve().parents[1]; q = 'handheld' if look == 'original' else look
O = P.OUTDIR / f'of_{tag}'; shutil.rmtree(O, ignore_errors=True); (O / 'pd/enhanced.look').mkdir(parents=True); (O / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': 'original' if look == 'original' else 'remastered', 'quality': q})); cfgkeys = {k: v for k, v in A.items() if not k.startswith('ROOD_')}; (O / 's.cfg').write_text((R / f'pc/defaults/{q}.cfg').read_text() + ''.join(f'{k} {v}\n' for k, v in cfgkeys.items()))
g = P.start(f'of{port}', port=port, fast=True, wait=120, window=win, env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None} | ({'ROOD_SNAPSHOT': str((K / f'open{load}.snap').resolve())} if load else {}) | {k: A.pop(k) for k in list(A) if k.startswith('ROOD_')}); g.sock.settimeout(100); L = open(O / 'log.txt', 'w')
try:
    None if load else g.wait_title(timeout=170); g.pause()
    print('at', g.status()['vsync'], f'{time.time() - T:.0f}s')
    for v1 in saves:
        while (v := g.status()['vsync']) < v1: g.run(min(300, v1 - v))
        print('saved', v1, str(g.call('snapshot', action='save', path=str((K / f'open{v1}.snap').resolve())))[:200], f'{time.time() - T:.0f}s', flush=True)
    for a in (x for x in sys.argv[4:] if '=' not in x):
        lo, hi = map(int, a.split('-'))
        while (v := g.status()['vsync']) < lo: g.run(min(300, lo - v))
        n0 = g.status()['presents']; g.call('present_dump', path=str((O / f'{lo}').resolve()), count=(hi - lo) * 4)
        while g.status()['vsync'] < hi:
            g.run(per); s = g.status(); e = g.call('cutscene').get('event') or {}; st = g.state(); print(lo, s['presents'] - n0, s['vsync'], st.get('zone'), st.get('room'), e.get('id'), e.get('running'), s.get('display_masked'), file=L, flush=True)
        g.call('present_dump', path=str((O / 'rest').resolve()), count=0); print(f'{time.time() - T:.0f}s', a, 'pictures', len(list(O.glob(f'{lo}*.ppm'))), 'presents', g.status()['presents'] - n0, flush=True)
except BaseException as x: print('STOPPED', type(x).__name__, x, P.log_tail(g, 600))
finally: P.finish(g)
