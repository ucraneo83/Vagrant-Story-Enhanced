"""The scenes of scenes_more.json in our version, one after another in one game; carries on where it stopped. usage: scene_more_pc.py PORT TAG LOOK STEP MAXFRAMES SECONDS [ID ...]   pictures game/PC-tests/sm_TAG/ID/00000.ppm (vsyncs since the room came up); (WSL: the Linux build, software drawing)"""
import sys, os, pathlib, json, shutil, time, struct; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
port, tag, look = int(sys.argv[1]), sys.argv[2], sys.argv[3]; step, most, secs = int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6]); want = sys.argv[7:]; T = time.time(); coarse = step; FINE = tuple(map(int, os.environ['VS_FINE'].split('-'))) if os.environ.get('VS_FINE') else None   # (VS_FINE=A-B: every picture from vsync A to B, A a multiple of STEP, and none elsewhere)
R = pathlib.Path(__file__).resolve().parents[1]; q = 'handheld' if look == 'original' else look; L = json.load(open(R / 'tests/scenes_more.json'))
O = P.OUTDIR / f'sm_{tag}'; (O / 'pd/enhanced.look').mkdir(parents=True, exist_ok=True); (O / 'pd/enhanced.look/settings.json').write_text(json.dumps({'look': 'original' if look == 'original' else 'remastered', 'quality': q})); (O / 's.cfg').write_text((R / f'pc/defaults/{q}.cfg').read_text() + os.environ.get('VS_SET', '').replace(';', '\n') + '\n'); SH = os.environ.get('VS_SHADERS')   # (VS_SET="key value;...": more settings; VS_SHADERS: a folder of shaders to try without a build)
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}
def free_gb():   # free memory of Windows (the run stops under 0.7 GB: other work goes on beside it)
    if P.LINUX: return 99
    import ctypes as c; b = c.create_string_buffer(64); c.memmove(b, (64).to_bytes(4, 'little'), 4); c.windll.kernel32.GlobalMemoryStatusEx(b); return int.from_bytes(b.raw[16:24], 'little') / 2 ** 30
def begin():
    g = P.start(f'sm{port}', card=str(R / 'game/PC-card-copy.mcd'), port=port, fast=True, wait=150, window='480x300' if P.LINUX else '640x400', env={'ROOD_SETTINGS': str(O / 's.cfg'), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None} | ({'ROOD_SHADERS': str(pathlib.Path(SH).resolve())} if SH else {}) | ({'VK_ICD_FILENAMES': '/usr/share/vulkan/icd.d/lvp_icd.json', 'VK_DRIVER_FILES': '/usr/share/vulkan/icd.d/lvp_icd.json', 'ROOD_SCALE': '1'} if P.LINUX else {})); g.sock.settimeout(120); g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    if SH: [os.utime(f) for f in pathlib.Path(SH).iterdir()]; time.sleep(10); g.run(4); print([l for l in P.log_tail(g, 9000).splitlines() if 'hader' in l][-3:])   # (read again when they change)
    g.run(400); g.call('snapshot', action='mark'); return g
again = set()   # scenes that stopped after a jump back: once more in a new game (`snapshot rewind`, a tool of the port's, does not survive every room)
q8 = lambda a: struct.unpack('<Q', bytes(g.read(a, 8)))[0]; done = 0; g = None; HOOK = {}
if os.environ.get('VS_HOOK'): exec(open(os.environ['VS_HOOK']).read(), HOOK)   # (VS_HOOK: a file with each(game, frame, symbols, folder), called at every picture)
Q = list(L.items())
while Q:
    k, s = Q.pop(0)
    d = O / k
    if (want and k not in want) or (not want and (d / 'log.txt').exists()): continue
    if time.time() - T > secs: print('time over at', k); break
    if free_gb() < .7: print(f'memory short: {free_gb():.2f} GB free, stopped before', k); break
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); note = ''
    try:
        jumped = bool(g)
        if g: g.call('snapshot', action='rewind'); g.run(10)   # (every scene starts from the same moment in the first room)
        g = g or begin(); z, r = s['zone'], s['room']; f = bytearray(1022)
        for a, b in s['flags'].items(): f[int(a) - 2] = b & 255
        g.write(NM['vs_main_stateFlags'] + 2, bytes(f)); a = g.call('room_goto', zone=z, room=r, enemies=True, scripts=True, **({'cell': s['cell']} if s['cell'] else {}))
        if not a.get('ok'): a = g.call('room_goto', zone=z, room=r, enemies=True, scripts=True, cell=[4, 0, 4, 0])
        swap = bool(os.environ.get('VS_FIRST')) and s['event'] >= 0   # (VS_FIRST: the event instead of the room's own script, as in scene_warp.lua)
        def instead():
            ph = g.read(NM['vs_event_playbackPhase'], 1)[0]; src = bytes(g.read(NM['vs_event_eventSource'], 2))
            if ph in (1, 2) and src != b'\0\0' and (g.state().get('zone'), g.state().get('room')) == (z, r): g.write(NM['_evtFile'], struct.pack('<h', s['event'])); g.write(NM['vs_event_eventSource'], b'\0\0'); return False
            return True
        for _ in range(600 if swap else 300):
            g.run(1 if swap else 2); st = g.state(); swap = swap and instead()
            if (st.get('zone'), st.get('room')) == (z, r): break
        else: note = 'not entered: ' + str(a.get('message'))[:120]
        end = min(most, int(s['frames'] * 1.5) + ((2400 if os.environ.get('VS_AFTER') else 400) if s['event'] < 0 else 7600 if os.environ.get('VS_AFTER') else 1100)) if not note else 0; ran = still = 0; asked = s['event'] < 0; v = 0; idle = 0; tries = 0; hit = s['event'] < 0   # (hit: the wanted event itself has run, not only the room's own before it)
        for _ in range(240):
            if not swap: break
            g.run(1); swap = instead()
        asked = asked or (bool(os.environ.get('VS_FIRST')) and s['event'] >= 0 and not swap)
        while v < end:
            c = g.call('cutscene').get('event') or {}; on = bool(c.get('running'))
            idle = 0 if on else idle + 1; hit = hit or (on and c.get('id') == s['event'] and c.get('state', 4) >= 3)
            if asked and not hit and not on and idle > 4 and tries < 8: asked = False   # (it did not take: once more)
            if not asked and os.environ.get('VS_AFTER'):   # (as in scene_warp.lua)
                if ran and idle > 1 and tries < 3: g.write(NM['_evtFile'], struct.pack('<h', s['event'])); g.write(NM['vs_event_eventSource'], b'\0\0'); g.write(NM['vs_event_isDirectEventRequest'], b'\1'); g.write(NM['vs_event_playbackPhase'], b'\1'); g.write(NM['_cameraMode'], b'\1\0\0\0'); g.write(NM['vs_battle_execMode'], b'\3\0\0\0'); asked = True; tries += 1; idle = 0; still = 0   # (mode 3, camera 1: the battle's own flow then ends the fight's actions and confirms the start, vs_event_enterQueuedOrPreparedCutscene)
            elif not asked and idle > 2:   # the event a trigger or another script starts: a trigger list of one that always holds
                t, own = q8(NM['_mpdClearedSection']), NM['pc_present_capture'] + 240   # (the list lies in a corner of a file name's buffer, never over the room's own: the room can change meanwhile)
                if t: g.write(own, struct.pack('<2B', 32, 0) + b'\xff' * 30 + struct.pack('<BHB', 0x20, s['event'], 255)); g.write(NM['_mpdClearedSection'], struct.pack('<Q', own)); [g.run(3) for _ in range(12) if not (g.call('cutscene').get('event') or {}).get('running')]; q8(NM['_mpdClearedSection']) == own and g.write(NM['_mpdClearedSection'], struct.pack('<Q', t)); asked = True; tries += 1; idle = 0; continue
            if v % 600 < step and free_gb() < .7: raise KeyboardInterrupt('memory short')
            ran, still = (ran + 1, 0) if on else (ran, still + step)
            if FINE: step = 1 if FINE[0] <= v < FINE[1] else coarse
            if FINE and v >= FINE[1]: break
            if HOOK: HOOK['each'](g, v, NM, d)
            if (hit and ran >= 3 and still > 200) or (not (hit and ran >= 3) and still > 1200): break
            p = d / f'{v:05}.ppm'; film = not FINE or step == 1; film and g.call('present_dump', path=str(p.resolve())); g.call('input', buttons=['circle'], vsyncs=4) if on and v % 24 < step else None;   # (outside a scene the button would draw the weapon)
            g.run(step); film and P.rood_rpc.wait_for_file(p, 60); v += step
        (d / 'log.txt').write_text(note or f'{v} vsyncs, script seen {ran}, event {"seen" if hit else "NOT seen"}'); done += 1; print(f'{time.time() - T:.0f}s', k, len(list(d.glob('*.ppm'))), 'pictures', note or f'script seen {ran}' + ('' if hit else ' EVENT NOT SEEN'), flush=True)
    except BaseException as x:
        print('STOPPED', k, type(x).__name__, str(x)[:120], P.log_tail(g, 200) if g else '', flush=True); None if isinstance(x, KeyboardInterrupt) else (d / 'log.txt').write_text(f'STOPPED {x}')
        if g: P.finish(g)
        g = None
        if isinstance(x, KeyboardInterrupt): break
        if jumped and k not in again: again.add(k); shutil.rmtree(d, ignore_errors=True); Q.insert(0, (k, s))
if g: P.finish(g)
