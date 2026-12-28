"""First boot of the Windows version: title screen, then Continue with a copied PSX memory card save."""
import sys, time, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
g = P.start('boot', card=sys.argv[1] if len(sys.argv) > 1 else None, fast=True); print('started after', round(g.started, 1), 's')
try:
    g.wait_title(timeout=240); g.pause(); print('title reached, vsync', g.status()['vsync']); P.shot(g, 'title')
    g.press('start', vsyncs=4, settle=90); P.shot(g, 'menu')
    for k in range(2): g.press('circle', vsyncs=3, settle=90); P.shot(g, f'press{k + 1}')
    g.run(500); P.shot(g, 'room'); print('state', {k: v for k, v in g.state().items() if k != 'actors'})
except Exception as x: print('STOPPED:', type(x).__name__, x)
print('--- end of log'); print(P.log_tail(g, 1800)); g.close()
