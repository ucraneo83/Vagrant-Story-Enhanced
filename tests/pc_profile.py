"""Where the Windows program's processor time goes: samples its busiest threads' position and names the function (game/PC-tests/nm.txt of the same build), with the callers found on the stack.
usage: pc_profile.py CARD PORT ROOM SECONDS [spell=Heal] [key=value ...]   spell: while Ashley casts it on himself (its particles)"""
import sys, pathlib, time, json, bisect, collections, ctypes as c, ctypes.wintypes as w; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
card, port, room, secs = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]); R = pathlib.Path(__file__).resolve().parents[1]; O = P.OUTDIR / f'pf{port}'; D = O / 'pd/enhanced.look'; D.mkdir(parents=True, exist_ok=True)
(D / 'settings.json').write_text(json.dumps({'look': 'remastered', 'quality': 'handheld'})); cfg = O / 's.cfg'; cfg.write_text((R / 'pc/defaults/handheld.cfg').read_text())
sym = sorted((int(a, 16), n) for a, t, n in (l.split(None, 2) for l in P.NM.read_text(errors='replace').splitlines() if len(l.split(None, 2)) == 3) if t in 'tTwW'); adr = [s[0] for s in sym]
K = c.WinDLL('kernel32', use_last_error=True); K.OpenThread.restype = K.CreateToolhelp32Snapshot.restype = c.c_void_p; H = c.c_void_p
class TE(c.Structure): _fields_ = [('size', w.DWORD), ('usage', w.DWORD), ('tid', w.DWORD), ('pid', w.DWORD), ('a', c.c_long), ('b', c.c_long), ('f', w.DWORD)]
class ME(c.Structure): _fields_ = [('size', w.DWORD), ('id', w.DWORD), ('pid', w.DWORD), ('g', w.DWORD), ('p', w.DWORD), ('base', c.c_void_p), ('bsize', w.DWORD), ('h', c.c_void_p), ('name', c.c_char * 256), ('path', c.c_char * 260)]
def threads(pid):
    s = K.CreateToolhelp32Snapshot(4, 0); e = TE(); e.size = c.sizeof(e); r = []; ok = K.Thread32First(H(s), c.byref(e))
    while ok: r += [e.tid] * (e.pid == pid); ok = K.Thread32Next(H(s), c.byref(e))
    K.CloseHandle(H(s)); return r
def modules(pid):
    s = K.CreateToolhelp32Snapshot(8 | 16, pid); e = ME(); e.size = c.sizeof(e); r = []; ok = K.Module32First(H(s), c.byref(e))
    while ok: r.append((e.base, e.bsize, e.name.decode(errors='replace'))); ok = K.Module32Next(H(s), c.byref(e))
    K.CloseHandle(H(s)); return sorted(r)
def used(h):
    t = [c.c_uint64() for _ in range(4)]; K.GetThreadTimes(H(h), *[c.byref(x) for x in t]); return t[2].value + t[3].value
g = P.start(f'pfrun{port}', card=card, port=port, fast=True, wait=300, window='1280x800', env={'ROOD_SETTINGS': str(cfg), 'ROOD_PLUGIN_DATA': str(O / 'pd'), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': None, 'ROOD_GI': None}); g.sock.settimeout(200); pid = g.processes[0].pid
try:
    g.wait_title(timeout=300); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); z, r = map(int, room.split('/')); g.call('room_goto', zone=z, room=r, enemies=True); g.run(500)
    spell = next((a[6:] for a in sys.argv[5:] if a.startswith('spell=')), None)
    for a in sys.argv[5:]:
        if a.startswith('spell='): continue
        k, v = a.split('='); g.lua(f'rood.settings.set("{k}", {v})')
    def cast():
        import struct
        NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; q = lambda a: struct.unpack('<Q', bytes(g.read(a, 8)))[0]; A = NM['vs_main_actions']; B = bytes(g.read(A, 256 * 52)); [g.write(A + i * 52 + 13, bytes([B[i * 52 + 13] | 128])) for i in range(256) if any(B[i * 52 + 28:i * 52 + 34])]
        st = q(q(NM['vs_battle_actors']) + 64); g.write(st + 28, struct.pack('<2h', 200, 200)); press = lambda b, k=20: g.press(b, vsyncs=2, settle=k); g.pause(); press('triangle', 50)
        while g.call('ui_menu').get('tab') != 'magick': press('r1')
        M = g.call('ui_menu')['magick']; sc = next(x for x in M['schools'] if any(y['name'] == spell for y in x['spells'])); k = [y['name'] for y in sc['spells']].index(spell)
        while g.call('ui_menu')['magick']['sub'] != sc['id']: press('r2')
        while g.call('ui_menu')['magick']['cursor'] != k: press('down', 4)
        press('circle', 40); press('circle', 30)
    if spell: cast()
    g.pause(False); time.sleep(.2 if spell else 2); mods = modules(pid); exe = next(m for m in mods if m[2].lower().endswith('.exe')); hs = {t: K.OpenThread(0x5A, False, t) for t in threads(pid)}; u = {t: used(h) for t, h in hs.items() if h}; v0 = g.status()['vsync']; time.sleep(1.5); u = {t: used(hs[t]) - x for t, x in u.items()}; top = sorted(u, key=u.get, reverse=True)[:3]
    v1 = g.status()['vsync']; print('processor ms per 1/60 s by thread:', [(t, round(u[t] / 1e4 / max(v1 - v0, 1), 1)) for t in top], flush=True); raw = c.create_string_buffer(1232 + 16); ctx = (c.addressof(raw) + 15) & ~15
    def name(a):
        for b, s, n in mods:
            if b <= a < b + s:
                if n != exe[2]: return n
                i = bisect.bisect_right(adr, a - exe[0] + 0x0000000000400000) - 1; return sym[i][1] if i >= 0 else '?'
        return None
    for t in top[:2]:
        leaf, incl, n, end, last = collections.Counter(), collections.Counter(), 0, time.time() + secs, used(hs[t]); stack = c.create_string_buffer(6144)
        while time.time() < end:
            time.sleep(.002)
            if K.SuspendThread(H(hs[t])) == 0xFFFFFFFF: continue
            c.c_uint32.from_address(ctx + 0x30).value = 0x100001; ok = K.GetThreadContext(H(hs[t]), H(ctx)); rip, rsp = c.c_uint64.from_address(ctx + 0xF8).value, c.c_uint64.from_address(ctx + 0x98).value; got = c.c_size_t(); K.ReadProcessMemory(H(int(g.processes[0]._handle)), H(rsp), stack, 6144, c.byref(got)) if ok else None; K.ResumeThread(H(hs[t])); now = used(hs[t])
            if not ok or now == last and name(rip) and name(rip).lower().startswith(('ntdll', 'win32u')): continue
            last = now; n += 1; a = name(rip); leaf[a] += 1; seen = {a}
            for q in (c.c_uint64 * (got.value // 8)).from_buffer(stack):
                if exe[0] <= q < exe[0] + exe[1]: seen.add(name(q))
            for x in seen: incl[x] += 1
        print(f'--- thread {t}: {n} samples\n in it:   ', ', '.join(f'{k} {100 * v / n:.0f}%' for k, v in leaf.most_common(28)), '\n on stack:', ', '.join(f'{k} {100 * v / n:.0f}%' for k, v in incl.most_common(60)), flush=True)
except BaseException as x: print('STOPPED', type(x).__name__, x)
finally: P.finish(g)
