"""PC version, no graphics: every optional extra switched on, its own tests run, a moment of play with all of them. usage: pc_plugins.py CARD PORT"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
g = P.start(f'plugins{sys.argv[2]}', card=sys.argv[1], port=int(sys.argv[2]), fast=True, env={'ROOD_RENDERER': 'null'}); g.sock.settimeout(60); bad = 0
try:
    g.wait_title(timeout=100); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400)
    for p in ('rood.storage', 'rood.crafting', 'rood.targeting', 'rood.fps_camera', 'rood.photo', 'enhanced.look'):
        g.call('lua', action='enable', plugin=p, enabled=True); g.run(20); q = g.lua_plugins()[p]; r = g.lua_test(plugin=p, timeout=60); f = [x for x in r.get('results', []) if x.get('status') not in ('passed', 'pass', 'skipped')]; ok = q.get('state') in ('loaded', 'on') and not r['failed']; bad += not ok
        print(p, q.get('state'), 'tests passed', r['passed'], 'failed', r['failed'], 'ok' if ok else f[:3], flush=True)
    for d in ('up', 'left', 'down', 'right', 'circle', 'triangle', 'cross', 'cross'): g.press(d, vsyncs=10, settle=40)
    g.call('settings', apply='qol_weapon_slots 1'); g.call('settings', apply='qol_skip_charging 1'); g.call('settings', apply='save_states 1'); g.run(300); w = g.call('weapon_slots'); print('quick slots', w['enabled'], 'player', bool(g.state().get('player'))); bad += not w['enabled']
    e = [l for l in P.log_tail(g, 200000).splitlines() if ' error: ' in l]; print('errors', e[:4]); bad += bool(e); print('all as expected' if not bad else f'{bad} WRONG')
except Exception as x: import traceback; traceback.print_exc(); bad = 1
P.finish(g); sys.exit(bad > 0)
