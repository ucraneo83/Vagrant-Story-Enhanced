"""A session saved and continued in a new process (what the game does by itself when the graphics device is lost): do the room's scripts still run? New Game, the first fight, saved there, continued;
the first knight falls: his event must run once and end. Builds up to 14: it started again for ever. usage (WSL): pc_resume.py PORT"""
import sys; import play_lib as L
port = int(sys.argv[1]); s = L.Play('resume_a', port=port); f = L.HERE / f'resume_{port}.snap'; good = False
try: s.g.press('start', vsyncs=4, settle=60); s.advance(limit=60000, quiet=150); print('saved in', s.where(), 'foes', len(s.foes())); s.g.call('snapshot', action='save', path=str(f))
finally: L.P.finish(s.g)
s = L.Play('resume_b', port=port + 1, snapshot=f, raw=True)
try:
    n = len(s.foes()); s.fight(limit=60); s.g.run(500); left = len(s.foes()); own = [s.flag(40), s.flag(41)]; loop = s.where() == '3/0' and s.busy()
    good = n == 2 and (s.where() != '3/0' or left < 2 and 1 in own and not loop); print('foes', n, '->', left, 'in', s.where(), 'their flags', own, 'event running for ever' if loop else '')
finally: L.P.finish(s.g); f.unlink(missing_ok=True)
print('all as expected' if good else 'WRONG: the events of the room do not run after the restart')
