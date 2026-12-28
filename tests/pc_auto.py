"""PC version, Equipment > Auto equip: are its choices the best ones? Every weapon, accessory, shield, glove and piece of armor in the bag is put on through the menu, and the GAME'S OWN damage routines (RPC enh_probe) say what each
combination does; the page's choice must be the strongest (or as strong), its numbers those of the game, and "Put back" must bring the old gear back. usage: pc_auto.py CARD PORT [SEED]"""
import sys, struct, pathlib, random, itertools, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
T0 = time.time(); port = int(sys.argv[2]); CFG = P.OUTDIR / f'auto{port}.cfg'; CFG.write_text('ui_menus 1\ninternal_resolution 1\n'); R = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 1); g = P.start(f'auto{port}', card=sys.argv[1], port=port, fast=True, wait=170, window='640x400', env={'ROOD_SETTINGS': str(CFG)}); g.sock.settimeout(60); bad = 0
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}; rd = lambda a, n: bytes(g.read(a, n)); INV = NM['vs_main_inventory']; WE, SH, BL, GR, AR = INV, INV + 0x100, INV + 0x280, INV + 0x540, INV + 0x640; IX = NM['vs_main_inventoryIndices']
def say(n, ok, *more):
    global bad; bad += not ok; print(f'{time.time() - T0:4.0f}s {n}:', 'ok' if ok else 'WRONG', *more, flush=True)
eq = lambda: g.call('ui_menu')['equipment']; press = lambda b, s=6: g.press(b, vsyncs=2, settle=s); SLOTS = ['weapon', 'shield', 'right_arm', 'left_arm', 'head', 'body', 'legs', 'accessory']
def ready():
    for _ in range(200):
        e = eq()
        if e['valid'] and not e['busy']: return e
        g.run(4)
    raise TimeoutError('busy')
def page(sub):
    for _ in range(4):
        if eq()['sub'] == sub: return ready()
        press('r2')
    raise TimeoutError(sub)
def wear(slot, inv):
    e = page('gear')
    if next(s for s in e['slots'] if s['id'] == SLOTS[slot])['inventory'] == inv: return
    while eq()['slot'] != SLOTS[slot]: press('down', 3)
    if inv < 0: press('square'); ready(); return
    press('circle'); 
    for _ in range(40):
        e = eq()
        if not e['loading']: break
        g.run(2)
    k = [c['inventory'] for c in e['candidates']].index(inv)
    while eq()['cursor'] != k: press('down', 2)
    press('circle'); ready()
worn = lambda: [s['inventory'] for s in page('gear')['slots']]
u64 = lambda a: struct.unpack('<Q', rd(a, 8))[0]
def me(): b = bytearray(rd(u64(u64(NM['vs_battle_actors']) + 64), 0x958)); struct.pack_into('<H', b, 60 + 0x110, 0); struct.pack_into('<H', b, 0x1D4 + 0xDC, 0); return bytes(b)     # without Phantom Points, as the page counts
FOE = bytearray(0x958); struct.pack_into('<4H', FOE, 32, 0, 20, 20, 20)
def ask(cases):       # (kind, Ashley, foe, source, limb, type, affinity) -> the game's damage, our rules off
    f, o = g.out / 'q.in', g.out / 'q.got'; f.write_bytes(b''.join(struct.pack('<iiIiiiIii2i6h', k, 0, 1, 0, limb, 0, 1, 0, src, 1, int(src == 0), *(0,) * 6) + bytes([1]) + bytes(19) + struct.pack('<I', ty << 27 | af << 29) + bytes(28) + a + bytes(b) for k, a, b, src, limb, ty, af in cases))
    n = g.call('enh_probe', **{'in': str(f), 'out': str(o)})['cases']; assert n == len(cases); r = o.read_bytes(); return [struct.unpack_from('<i', r, i * 112)[0] for i in range(n)]
def foe(cls, str_=20): b = bytearray(FOE); b[0x37] = cls; struct.pack_into('<4H', b, 34, str_, str_, str_, str_); return bytes(b)
def offense(a): return ask([(0, a, foe(c), 0, 0, 0, 0) for c in range(6)]), ask([(1, a, foe(0), 0, 0, 0, e) for e in range(2, 8)])
def guard(a, magic): # what is taken off a blow of 2000: by class, over the three types and the five armored places
    if magic: v = ask([(1, a, foe(0, 2000), 1, l, 0, e) for l in range(5) for e in range(2, 8)]); return [2000 - sum(v) / len(v)] * 6
    return [2000 - sum(v) / len(v) for v in (ask([(0, a, foe(c, 2000), 1, l, t, 1) for l in range(5) for t in (1, 2, 3)]) for c in range(6))]
mean = lambda v: sum(v) / len(v)
try:
    g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(400); g.call('room_goto', zone=9, room=3, enemies=True, cell=[2, 0, 14, 0]); g.run(600); s8 = lambda lo, hi, n: struct.pack(f'{n}b', *[R.randint(lo, hi) for _ in range(n)])
    # more gear: four weapons (category, damage type), two shields, armor for each place, a second accessory
    for k, (cat, ty) in enumerate(((3, 2), (1, 3), (4, 1), (7, 1)), 1):
        b = bytearray(rd(BL, 44)); b[0:4] = bytes([20 + k, 20 + k, 28, cat]); struct.pack_into('<4H', b, 4, 10000, 100, R.choice((10000, 6000)), 0); b[12:15] = s8(2, 24, 3); b[16] = b[16] & ~3 | ty; b[24:30] = s8(-9, 25, 6); b[32:39] = s8(-9, 25, 7); b[42] = b[43] = k + 1; g.write(BL + 44 * k, bytes(b))
        q = bytearray(rd(GR, 16)); struct.pack_into('<HH', q, 12, k + 1, k + 1); g.write(GR + 16 * k, bytes(q)); w = bytearray(rd(WE, 32)); w[0:4] = bytes([k + 1, k + 1, k + 1, 0]); w[4:8] = bytes(4); w[8] = 9 + k; g.write(WE + 32 * k, bytes(w))
    for k in range(2):
        s = bytearray(48); s[0] = k + 1; s[4:8] = bytes([127 + 3 * k, 1 + 3 * k, 102 + k, 1]); struct.pack_into('<4H', s, 8, 5000, 50, 4000, 0); s[17:20] = s8(1, 14, 3); s[20:24] = s8(0, 9, 4); s[24:30] = s8(-5, 20, 6); s[32:39] = s8(-5, 20, 7); struct.pack_into('<H', s, 40, 3 + k); s[43] = k + 1; g.write(SH + 48 * k, bytes(s))
    A = [bytearray(rd(AR + 40 * i, 40)) for i in range(16)]; have = [i for i in range(16) if A[i][0]]; n = len(have)
    for i in [i for i in have if A[i][3] != 5 or i == next(j for j in have if A[j][3] == 5)] + [next(j for j in have if A[j][3] == 5)]:
        a = bytearray(A[i]); a[13:16] = s8(1, 12, 3); a[16:20] = s8(0, 9, 4); a[20:26] = s8(-8, 20, 6); a[28:35] = s8(-8, 20, 7); a[38] = 0; k = next(j for j in range(16) if not A[j][0]); a[39] = k + 1; A[k] = a; g.write(AR + 40 * k, bytes(a))
    press('triangle', 60)
    for _ in range(12):
        if g.call('ui_menu').get('tab') == 'equipment': break
        press('r1', 20)
    start = worn(); inv = lambda cats: [i for i in range(16) if A[i][0] and A[i][3] in cats]; print('worn', start, 'weapons 5, shields 2, armor', [(i, A[i][3]) for i in inv(range(8))]); page('auto'); styles = eq()['styles']; say('the old gear can not be put back yet', eq()['undo'] == 0)
    # what the game says about the worn set
    a = me(); ph, mg = offense(a); say('attack of what is worn', abs(mean(ph) - styles[0]['before'][0]) <= 1, round(mean(ph), 1), styles[0]['before'][0]); say('magic of what is worn', abs(mean(mg) - styles[1]['before'][1]) <= 1, round(mean(mg), 1), styles[1]['before'][1]); say('attack by class', all(abs(ph[c] - styles[6 + c]['before'][0]) <= 1 for c in range(6)), ph, [styles[6 + c]['before'][0] for c in range(6)])
    # every weapon with every accessory
    kind = {0: 2}; kind.update({1: 2, 2: 3, 3: 1, 4: 1}); two = {0: 0, 1: 1, 2: 0, 3: 0, 4: 1}; table = {}
    for acc in inv((7,)):
        for w in range(5): wear(7, acc); wear(0, w); table[w, acc] = offense(me())
    print(f'{time.time() - T0:4.0f}s', {k: (round(mean(v[0])), round(mean(v[1]))) for k, v in table.items()})
    def best(i, value, allowed):
        s = styles[i]['wear']; mine = value(table[s[0], s[7]]); top = max(value(v) for k, v in table.items() if allowed(k[0])); say(f'style {i} weapon and accessory', allowed(s[0]) and mine >= top - 1, 'chosen', s[0], s[7], round(mine, 1), 'best', round(top, 1))
        say(f'style {i} hands', (s[1] < 0) == bool(two[s[0]]))
    best(0, lambda v: mean(v[0]), lambda w: True); best(1, lambda v: mean(v[1]), lambda w: True)
    for t in range(3): best(3 + t, lambda v: mean(v[0]), lambda w, t=t: kind[w] == t + 1)
    for c in range(6): best(6 + c, lambda v, c=c: v[0][c], lambda w: True)
    s = styles[2]['wear']; say('defense: one hand and a shield', not two[s[0]] and s[1] >= 0); say('its weapon is the strongest for one hand', mean(table[s[0], s[7]][0]) >= max(mean(v[0]) for (w, a), v in table.items() if not two[w] and a == s[7]) - 1)
    # shields and armor: each place on its own, the rest unchanged
    wear(0, 0); pieces = {1: [0, 1], 4: inv((2,)), 5: inv((3,)), 6: inv((4,))}; arms = inv((5,)); got = {}
    for slot, L in pieces.items():
        for i in L: wear(slot, i); b = me(); got[slot, i] = guard(b, 0), guard(b, 1)
    for x in arms:
        other = next(j for j in arms if j != x); wear(2, -1); wear(3, -1); wear(2, x); b = me(); got[2, x] = guard(b, 0), guard(b, 1); wear(2, -1)
    for i, st in enumerate(styles):
        m, v = (1, lambda r: r[1][0]) if i == 1 else (0, (lambda r, c=i - 6: r[0][c]) if i >= 6 else lambda r: mean(r[0])); wrong = []
        for slot, L in pieces.items():
            if st['wear'][slot] < 0: continue
            mine, top = v(got[slot, st['wear'][slot]]), max(v(got[slot, j]) for j in L)
            if mine < top - .7: wrong.append((SLOTS[slot], st['wear'][slot], round(mine, 1), round(top, 1)))
        order = sorted((v(got[2, j]) for j in arms), reverse=True); mine = sorted((v(got[2, j]) for j in st['wear'][2:4]), reverse=True)
        if st['wear'][2] == st['wear'][3] or mine[0] < order[0] - .7 or mine[1] < order[1] - .7: wrong.append(('arms', st['wear'][2:4], mine, order))
        say(f'style {i} shield and armor', not wrong, *wrong)
    # equip all, put back: from the first set
    for s, i in enumerate(start): wear(s, i) if s not in (2, 3) else None
    wear(2, -1); wear(3, -1); wear(2, start[2]); wear(3, start[3]); say('the first set again', worn() == start, worn())
    for i in range(12):
        page('auto')
        while eq()['style'] != i: press('down', 2)
        want = ready()['styles'][i]; before = worn(); page('auto'); press('circle'); ready(); e = eq(); now = worn(); a = me(); ph, mg = offense(a); c = i - 6
        ok = now == want['wear'] and abs((ph[c] if i >= 6 else mean(ph)) - want['after'][0]) <= 1 and abs(mean(mg) - want['after'][1]) <= 1; page('auto'); again = eq()['styles'][i]['changes']; undo = eq()['undo']; press('square'); ready(); back = worn()
        say(f'style {i} put on, numbers true, put back', ok and again == 0 and undo == int(want['changes'] > 0) and back == before, now, 'attack', round(ph[c] if i >= 6 else mean(ph), 1), want['after'][0], 'magic', round(mean(mg), 1), want['after'][1], 'back', back == before)
    say('put back only once', (page('auto'), press('square'), ready(), worn())[3] == start)
    for i in (1, 2, 4): g.write(WE + 32 * i, bytes(32))       # only the edged sword and the blunt mace are left
    page('auto'); g.run(10); st = eq()['styles']; say('no piercing weapon: said so, and nothing happens', st[5]['ok'] == 0 and st[4]['ok'] == 1)
    while eq()['style'] != 5: press('down', 2)
    press('circle'); ready(); say('... really nothing', worn() == start)
    print('all as expected' if not bad else f'{bad} WRONG')
except BaseException as x: import traceback; print('STOPPED', type(x).__name__, x, traceback.format_exc()[-600:], P.log_tail(g, 500))
P.finish(g)
