"""Pictures of the weak-hit note, the weapon switch and SAME BUTTON! in the remastered look. usage: pc_hints.py CARD PORT"""
import os, sys, struct, pathlib, time, shutil; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
cfg = P.OUTDIR / f'hints{sys.argv[2]}.cfg'; shutil.copy(P.ROOT.parent.parent / f"pc/defaults/{os.environ.get('PH_QUALITY', 'balanced')}.cfg", cfg); g = P.start(f'hints{sys.argv[2]}', card=sys.argv[1], port=int(sys.argv[2]), wait=120, fast=True, window=os.environ.get('PH_WINDOW', '1280x720'), env={'ROOD_SETTINGS': str(cfg), 'ROOD_LIGHTING_PRESET': None, 'ROOD_BUTTON_PROMPTS': 'xbox', 'ROOD_GI': None}); g.sock.settimeout(90)
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; u = lambda a, k: int.from_bytes(bytes(g.read(a, k)), 'little'); stats = lambda s: u(u(NM['vs_battle_actors'] + 8 * s, 8) + 64, 8); wr = lambda f, a, v: g.write(a, struct.pack('<' + f, v))
def picture(n):
    try: g.redraw() if hasattr(g, 'redraw') else None; g.present_screenshot(str(g.out / f'{n}.ppm'), timeout=30)
    except Exception as x: None if (g.out / f'{n}.capture.ppm').exists() else print('no picture', n, x)
try:
    g.wait_title(timeout=120); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); INV = NM['vs_main_inventory']; b = bytearray(g.read(INV + 0x280, 44)); b[0:4] = bytes([1, 1, 1, 1]); b[42] = b[43] = 2; g.write(INV + 0x280 + 44, b); q = bytearray(g.read(INV + 0x540, 16)); struct.pack_into('<HH', q, 12, 2, 2); g.write(INV + 0x550, q); w = bytearray(g.read(INV, 32)); w[0:4] = bytes([2, 2, 2, 0]); w[8] = 13; g.write(INV + 32, w)
    g.call('input', buttons=['l2'], vsyncs=200); g.run(24); g.call('input', buttons=['l2', 'r1'], vsyncs=4); g.run(4); g.call('input', buttons=['l2'], vsyncs=60); g.run(24); picture('switch'); g.run(200)
    g.call('room_goto', zone=9, room=3, enemies=True, cell=[2, 0, 14, 0]); g.run(600); foe = min(a['slot'] for a in g.state()['actors'] if a['slot'])
    for l in range(6):
        for j in range(7): wr('h', stats(foe) + 920 + 220 * l + 16 + 2 * j, 90 if j else 60)
    wr('H', stats(foe) + 34, 170)
    for t in range(12):
        wr('h', stats(0) + 24, 300); m = u(NM['vs_battle_execMode'], 4)
        if m == 0: g.run(20); continue
        if not u(u(NM['vs_battle_actors'], 8) + 36, 4) & 1: g.press('circle', vsyncs=4, settle=60); continue
        g.press('circle', vsyncs=4, settle=45); line = bytes(g.read(NM['pc_enh_hint_line'], 60)); print('try', t, 'mode', u(NM['vs_battle_execMode'], 4), 'note', line[11:line.index(0xE7, 11)].hex() if 0xE7 in line[11:] else '')
        if u(NM['vs_battle_execMode'], 4) == 1: g.run(20); continue
        g.run(30); picture('note'); break
    S = NM['vs_battle_renderBattleAbilityTimingResult']; r = g.lua('return rood.dev and rood.dev.show and rood.dev.show("status", { timing = "same_button", hold = true })'); g.run(10); picture('same'); print('same', r.get('ok'), r.get('output'))
except Exception as x: print('STOPPED', type(x).__name__, x)
P.finish(g)
