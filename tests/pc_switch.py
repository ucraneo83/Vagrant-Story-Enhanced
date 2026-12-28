"""PC version, no graphics: the L2 + R1/L1 weapon switch in play. usage: pc_switch.py CARD PORT
Weapons are made from the starting one: 2 dagger, 3 great sword (two-handed). A shield is put on first."""
import sys, struct, pathlib, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
g = P.start(f'switch{sys.argv[2]}', card=sys.argv[1], port=int(sys.argv[2]), fast=True, env={'ROOD_RENDERER': 'null'}); g.sock.settimeout(60); T = time.time(); bad = 0
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}
rd = lambda f, a: struct.unpack('<' + f, bytes(g.read(a, struct.calcsize(f))))[0]; wr = lambda f, a, v: g.write(a, struct.pack('<' + f, v))
INV = NM['vs_main_inventory']; WE, SH, BL, GR = INV, INV + 0x100, INV + 0x280, INV + 0x540
actor = lambda: rd('Q', NM['vs_battle_actors']); st = lambda: rd('Q', actor() + 64)
def give(slot, cls, id_, model):
    k = slot - 1; b = bytearray(g.read(BL, 44)); b[0:4] = bytes([id_, id_, model, cls]); b[42] = b[43] = slot; g.write(BL + 44 * k, b)
    q = bytearray(g.read(GR, 16)); struct.pack_into('<HH', q, 12, slot, slot); g.write(GR + 16 * k, q); w = bytearray(g.read(WE, 32)); w[0:4] = bytes([slot, slot, slot, 0]); w[4:8] = bytes(4); w[8] = 9 + slot; g.write(WE + 32 * k, w)
def info():
    s = st(); return dict(weapon=rd('B', s + 60 + 0x10D), equipped=[k + 1 for k in range(8) if rd('B', WE + 32 * k + 3)], cls=rd('B', actor() + 41), drawn=rd('I', actor() + 36) & 1, dp=rd('H', s + 60 + 0x114), pp=rd('H', s + 60 + 0x110), shield=rd('B', s + 468 + 0xDA), mode=rd('i', NM['vs_battle_execMode']))
def idle(limit=900):
    n = 0
    while n < limit:
        g.run(5); n += 5; w = g.call('weapon_slots')
        if w['field_mode'] == 1 and not w['loading']: return n
    return -1
def ring(taps, button='r1'):
    g.call('input', buttons=['l2'], vsyncs=600); g.run(24); mode = rd('i', NM['vs_battle_execMode'])
    for _ in range(taps): g.call('input', buttons=['l2', button], vsyncs=4); g.run(4); g.call('input', buttons=['l2'], vsyncs=600); g.run(14)
    text = rd('i', NM['vs_battle_textBoxes']) if False else None; g.call('input', buttons=['l2'], vsyncs=1); g.run(3); n = idle(); g.run(30); return mode, n
def check(name, got, **want):
    global bad; wrong = {k: (got[k], v) for k, v in want.items() if got[k] != v}; bad += bool(wrong); print(f'{time.time() - T:4.0f}s {name}:', got, 'ok' if not wrong else f'WRONG {wrong}', flush=True)
try:
    g.wait_title(timeout=100); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(500); wr('i', NM['pc_enh_wear'], 1); print('weapon 1', bytes(g.read(WE, 9)).hex(), 'blade', bytes(g.read(BL, 44)).hex()); check('start', info(), weapon=1, mode=1)
    give(2, 1, 1, 1); give(3, 3, 25, 28); s = st()
    sh = bytearray(48); sh[0:2] = b'\1\1'; sh[4:8] = bytes([127, 1, 102, 1]); struct.pack_into('<4H', sh, 8, 5000, 50, 4000, 20); sh[17] = 5; sh[43] = 1; g.write(SH, sh)      # a shield worn by its flag
    wr('H', s + 60 + 0x114, 7000); wr('H', s + 60 + 0x110, 0); before = info(); print('ring', ring(1)); check('L2 + R1', info(), weapon=2, equipped=[2], cls=1, mode=1, drawn=0)
    kept = rd('H', BL + 8); print('blade 1 in the bag has DP', kept, 'worn weapon had', before['dp']); bad += abs(kept - before['dp']) > 100
    print('ring', ring(1)); check('L2 + R1: the great sword', info(), weapon=3, equipped=[3], cls=3, mode=1, shield=0); off = rd('B', SH + 1); print('two-handed: shield put away', off == 0); bad += off != 0
    print('ring', ring(1)); check('L2 + R1: around to the first', info(), weapon=1, equipped=[1], cls=2, mode=1, shield=1); print('the shield is back on', rd('B', SH + 1) == 1); bad += rd('B', SH + 1) != 1; bad += abs(info()['dp'] - kept) > 100
    print('ring', ring(1, 'l1')); check('L2 + L1: back to the great sword', info(), weapon=3, cls=3, mode=1)
    print('ring', ring(3)); check('three taps = the same weapon: nothing happens', info(), weapon=3, mode=1)
    print('ring', ring(0)); check('L2 alone: nothing happens', info(), weapon=3, mode=1)
    g.press('circle', vsyncs=4, settle=90); check('drawn', info(), drawn=1); print('ring', ring(2)); check('with the weapon drawn', info(), weapon=2, cls=1, drawn=1, mode=1)
    wr('i', NM['pc_enh_switch'], 0); print('ring', ring(1)); check('switched off: nothing happens', info(), weapon=2, mode=1); wr('i', NM['pc_enh_switch'], 1)
    print('ring', ring(1, 'l1')); check('on again', info(), weapon=1, cls=2, drawn=1, mode=1)
    print('all as expected' if not bad else f'{bad} WRONG')
except Exception as x: import traceback; traceback.print_exc(); print(P.log_tail(g, 900)); bad += 1
P.finish(g); sys.exit(bad > 0)
