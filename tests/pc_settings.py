"""The settings panel in the game (documentation/50): the shortcut opens it on the title screen, in the field and over the game's menu; the game stands still; every page, a page inside a page; Reduced flashing, God mode; save and load from it;
Resume, Escape; Quit game ends the program. Pictures in game/PC-tests/settings_LOOK. usage: pc_settings.py PORT CARD [LOOK] [WxH]     LOOK original: with the original's menus and picture"""
import sys, pathlib, json, shutil, time, struct; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
R = pathlib.Path(__file__).resolve().parents[1]; look = sys.argv[3] if len(sys.argv) > 3 else 'remastered'; size = sys.argv[4] if len(sys.argv) > 4 else '1280x800'; O = P.OUTDIR / f'settings_{look}'; shutil.rmtree(O, ignore_errors=True); (O / 'pd/enhanced.look').mkdir(parents=True)
(O / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': look, 'quality': 'handheld'})); (O / 's.cfg').write_text((R / 'pc/defaults/handheld.cfg').read_text() + ('ui_menus original\n' if look == 'original' else 'ui_scale 100\nui_text_min 2.2\n'))
LVP = '/usr/share/vulkan/icd.d/lvp_icd.json'   # (Linux: the processor draws; slow, for pictures of that build)
g = P.start('settings_' + look, card=sys.argv[2], port=int(sys.argv[1]), window=size, wait=150, fast=P.LINUX, env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None, 'SDL_VIDEO_DRIVER': 'offscreen', **({'VK_ICD_FILENAMES': LVP, 'VK_DRIVER_FILES': LVP, 'ROOD_SCALE': '1', 'ROOD_LIGHTING_PRESET': 'original', 'ROOD_GI': '0'} if P.LINUX else {})}); bad = 0; g.sock.settimeout(90)
proc = g.processes[0]; NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; num = lambda n: struct.unpack('<i', bytes(g.read(NM[n], 4)))[0]; is_open = lambda: num('pc_enh_menu_open') if 'pc_enh_menu_open' in NM else num('is_open')
UP, DOWN, LEFT, RIGHT, OK, BACK = 1, 2, 4, 8, 16, 32; TOP = ['Picture', 'Widescreen', 'Accessibility', 'Volume', 'Controls', 'Game options', 'Save states', 'Reset game', 'Resume', 'Quit game']
def text(): time.sleep(.04); return bytes(g.read(NM['pc_enh_panel_text'], 256)).split(b'\0')[0].decode('latin-1').split('|')
def tap(b, n=1):
    for _ in range(n):
        g.write(NM['pc_enh_test_buttons'], struct.pack('<i', b))
        for _ in range(60):
            if num('pc_enh_test_buttons') == 0: break
            time.sleep(.01)
def pic(n): p = O / f'{n}.ppm'; time.sleep(.3); g.call('present_dump', path=str(p.resolve())); P.rood_rpc.wait_for_file(p, 30)
def check(what, ok, more=''):
    global bad; bad += not ok; print(what, 'ok' if ok else f'WRONG {more}', flush=True)
def row(label):
    seen = []
    for _ in range(60):
        t = text()
        if len(t) > 1 and t[1] == label: return True
        if len(seen) > 2 and t[:2] == seen[0]: break   # once round
        seen.append(t[:2]); tap(DOWN)
    return False
def chord(second='start'): g.pause(False); g.call('input', buttons=['select', second], vsyncs=60); time.sleep(2.2)
def run(s): g.pause(False); time.sleep(s)
try:
    g.wait_title(timeout=170); run(3); pic('hint'); check('no plugin fails', ' error: ' not in ''.join(l for l in P.log_tail(g, 99999).splitlines(True) if l.startswith('[lua]'))); chord(); check('title: Select + Start opens the settings', is_open() == 1 and text()[1] == 'Picture', text()); pic('start_settings'); tap(BACK); check('  back closes them', is_open() == 0)
    g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(40):   # (the lists of the game's own Load screen)
        g.press('circle', vsyncs=3, settle=60)
        if num('pc_game_phase') == 0: break
    check('a game is loaded', num('pc_game_phase') == 0)
    run(7); pic('field'); chord(); check('field: they open', is_open() == 1, text()); v = g.status()['vsync']; time.sleep(1.5); check('  the game stands still', g.status()['vsync'] == v, (v, g.status()['vsync'])); pic('settings')
    for i, name in enumerate(TOP): check('  row ' + name, text()[1] == name, text()); tap(DOWN)
    INSIDE = {'Picture': [('Look', 'look'), ('Graphics', 'graphics'), ('Interface', 'interface')], 'Controls': [('Keyboard', 'keyboard'), ('Controller', 'controller')], 'Game options': [('Enhanced balance', 'balance'), ('Enhanced help', 'help'), ('Plugins', 'plugins')]}
    for label, name in (('Picture', 'picture'), ('Widescreen', 'widescreen'), ('Accessibility', 'accessibility'), ('Controls', 'controls'), ('Game options', 'gameoptions'), ('Save states', 'savestates')):
        check(label, row(label)); tap(OK); check('  opens', text()[0] != 'settings', text()); pic(name)
        for sub, n in INSIDE.get(label, []): check('  ' + sub, row(sub)); tap(OK); check('    opens', text()[0] != ('display' if label == 'Picture' else 'controls' if label == 'Controls' else 'gameplay'), text()); pic(n); tap(BACK); check('    back on its row', text()[1] == sub, text())
        if name == 'accessibility': check('  Reduced flashing, off', row('Reduced flashing') and num('pc_enh_reduced_flash') == 0); tap(RIGHT); check('    on', num('pc_enh_reduced_flash') == 1); tap(LEFT); check('    off', num('pc_enh_reduced_flash') == 0)
        if name == 'gameoptions': check('  God mode, off', row('God mode (testing)') and num('pc_enh_god') == 0); tap(OK); check('    on', num('pc_enh_god') == 1); tap(OK); check('    off', num('pc_enh_god') == 0)
        if name != 'savestates': tap(BACK)
    check('  slot', row('Slot')); [tap(RIGHT) for _ in range(6)]; check('  slot 7', text()[2] == '7', text()); check('  Save now', row('Save now')); tap(OK); check('    asks for a second press', is_open() == 1); tap(OK); run(1.5); t = P.log_tail(g, 6000); check('    saved, the panel is gone', 'Saved to slot 7' in t and is_open() == 0, t[-300:])
    g.press('triangle', vsyncs=3, settle=60); run(.5); chord('l3'); check('over the game\'s menu: Select + L3 opens them', is_open() == 1, text()); pic('over_menu'); tap(BACK); run(.3); g.press('triangle', vsyncs=3, settle=60)
    chord(); row('Save states'); tap(OK); check('Load now', row('Load now')); pic('savestates_full'); tap(OK); tap(OK); run(2); t = P.log_tail(g, 6000); check('  loaded', 'Loaded slot 7' in t, t[-300:]); pic('after_load')
    m0 = g.status()['vsync']; run(1); check('  the game goes on', g.status()['vsync'] > m0 and is_open() == 0)
    chord(); check('Resume', row('Resume')); tap(OK); m0 = g.status()['vsync']; run(1); check('  the game goes on', g.status()['vsync'] > m0 and is_open() == 0)
    key = lambda k: (g.call('editor_input', keys=[k]), time.sleep(.5))   # (as the keyboard sends it, down and up at once)
    key('escape'); check('Esc opens them', is_open() == 1); key('enter'); check('  Enter opens Picture', text()[0] == 'display', text()); key('escape'); check('  Esc goes back', is_open() == 1 and text()[0] == 'settings', text()); key('escape'); check('  and closes them', is_open() == 0); m0 = g.status()['vsync']; run(1); check('  the game goes on', g.status()['vsync'] > m0)
    chord(); row('Quit game'); tap(OK); pic('quit'); check('Quit game asks for a second press', proc.poll() is None and text()[1] == 'Quit game')
    try: g.write(NM['pc_enh_test_buttons'], struct.pack('<i', OK))
    except Exception: pass
    for _ in range(80):
        if proc.poll() is not None: break
        time.sleep(.1)
    check('  then the program ends cleanly', proc.poll() == 0, proc.poll()); print('all as expected' if not bad else 'WRONG', flush=True)
except BaseException as x: bad += 1; print('STOPPED', type(x).__name__, x, P.log_tail(g, 600))
finally:
    if proc.poll() is None: P.finish(g)
sys.exit(bool(bad))
