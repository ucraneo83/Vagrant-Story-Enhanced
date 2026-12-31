"""A key remapped on the panel's page Keyboard, with key presses as the keyboard sends them; it plays then, is kept in the settings, and Standard buttons takes it back. usage (Windows, graphics): pc_remap.py PORT"""
import sys, pathlib, time, struct; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
O = P.OUTDIR / 'remap'; O.mkdir(parents=True, exist_ok=True); (O / 's.cfg').unlink(missing_ok=True); g = P.start('remap', port=int(sys.argv[1]), window='1280x800', wait=150, env={'ROOD_SETTINGS': str(O / 's.cfg'), 'SDL_VIDEO_DRIVER': 'offscreen'}); bad = 0
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; num = lambda n: struct.unpack('<i', bytes(g.read(NM[n], 4)))[0]; text = lambda: (time.sleep(.15), bytes(g.read(NM['pc_enh_panel_text'], 256)).split(b'\0')[0].decode('latin-1').split('|'))[1]
key = lambda k: (g.call('editor_input', keys=[k]), time.sleep(.35)); tap = lambda b: (g.write(NM['pc_enh_test_buttons'], struct.pack('<i', b)), time.sleep(.15))
def check(what, ok, more=''): global bad; bad += not ok; print(what, 'ok' if ok else f'WRONG {more}', flush=True)
def row(label):
    for _ in range(40):
        if text()[1] == label: return
        tap(2)
    raise RuntimeError('no row ' + label)
try:
    g.wait_title(timeout=120); g.pause(False); time.sleep(3); key('escape'); row('Controls'); key('enter'); key('enter'); check('the page Keyboard', text()[:2] == ['Keyboard', 'Circle'], text()); before = text()[2]
    key('enter'); check('asks for the key', text()[0] == 'CAPTURE', text()); p = O / 'capture.ppm'; g.call('present_dump', path=str(p.resolve())); P.rood_rpc.wait_for_file(p, 20); key('escape'); check('  Esc keeps it, the page stays', text() == ['Keyboard', 'Circle', before] and num('pc_enh_menu_open') == 1, text())
    key('enter'); key('k'); check('  K is the camera: refused, asks on', text()[0] == 'CAPTURE'); key('7'); t = text(); check('  7 is Circle now', t[:2] == ['Keyboard', 'Circle'] and '7' in t[2] and t[2] != before, t); key('escape'); key('escape'); key('escape'); check('closed', num('pc_enh_menu_open') == 0); time.sleep(1.5); s = (O / 's.cfg').read_text(); check('  kept in the settings', any(l.startswith('bind_key_circle') and '7' in l.split(None, 1)[1].lower().split(',')[0:2] for l in s.splitlines()), [l for l in s.splitlines() if 'circle' in l])
    key('escape'); row('Controls'); key('enter'); key('enter'); row('Standard buttons'); key('enter'); check('Standard buttons: a second press', text()[1] == 'Standard buttons'); key('enter'); row('Circle'); check('  Circle as before', text()[2] == before, (text(), before)); print('all as expected' if not bad else 'WRONG')
except BaseException as x: bad += 1; print('STOPPED', type(x).__name__, x, P.log_tail(g, 500))
finally: P.finish(g)
sys.exit(bool(bad))
