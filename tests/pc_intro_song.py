"""The intro film's song: in the original it plays on over the title menu after a skip, stops by itself 4401 fields after the film's first
picture, and at once on New Game or Continue (TITLE.PRG 22C.c: stopMovieIfComplete, stopIntroMovie). Measures the PC version's sound output.
usage: pc_intro_song.py menu|newgame [port]"""
import sys, pathlib, wave, array, math; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
case = sys.argv[1]; port = int(sys.argv[2]) if len(sys.argv) > 2 else 47431
wav = P.OUTDIR / f'intro_{case}.wav'; wav.unlink(missing_ok=True)
g = P.start('intro_' + case, port=port, fast=True, movies=True, env={'ROOD_AUDIO': f'wav:{wav}', 'ROOD_RENDERER': 'null'}); marks = {}
v = lambda: g.status()['vsync']; cd = lambda: g.call('spu')['xa_cd_pending']
def until(what, ok, limit, step=30):
    t = v()
    while not ok():
        if v() - t > limit: raise SystemExit(f'FAIL {what}: not within {limit} fields')
        g.run(step)
    marks[what] = v(); print(what, v(), flush=True)
try:
    g.pause(); until('film sound starts', lambda: cd() > 0, 4000); g.run(600);
    g.press('circle', vsyncs=4, settle=0); marks['skip pressed'] = v(); g.run(200); print('song in the menu after the skip:', cd() > 0)
    if case == 'newgame': g.run(300); g.press('circle', vsyncs=4, settle=0); marks['New Game pressed'] = v()
    until('song stops', lambda: cd() == 0, 5000, 2); g.run(300)
finally: P.finish(g)
print(marks); print('film start to stop:', marks['song stops'] - marks['film sound starts'], 'fields (original 4401)' if case == 'menu' else 'fields')
w = wave.open(str(wav)); rate = w.getframerate(); a = array.array('h', w.readframes(w.getnframes())); ch = w.getnchannels(); n = rate * ch
print('loudness per second:', [round(math.sqrt(sum(x * x for x in a[i:i + n:7]) / max(1, len(a[i:i + n:7])))) for i in range(0, len(a), n)])
