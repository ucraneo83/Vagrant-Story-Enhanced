"""PC version, no graphics, original-style menus: equipment comparison and workshop preview. usage: pc_gear.py CARD PORT equip|craft0|craft1|craft2 [pictures]
equip: a second weapon with chosen numbers; the difference column and the EQP colors must be its numbers less the worn weapon's.
craft0-2 (blades, shields, armor): the numbers in the list for the second item = the final preview = the item really made; L1 shows the item itself."""
import sys, struct, pathlib, time; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import pc_game as P
what = sys.argv[3]; pics = len(sys.argv) > 4; g = P.start(f'gear{sys.argv[2]}', card=sys.argv[1], port=int(sys.argv[2]), fast=True, wait=170, env={'ROOD_RENDERER': 'vulkan' if pics else 'null', 'ROOD_SCALE': '2'}); g.sock.settimeout(60); T = time.time(); bad = 0
NM = {l.split()[2]: int(l.split()[0], 16) for l in open(P.NM) if len(l.split()) == 3}
rd = lambda f, a: struct.unpack('<' + f, bytes(g.read(a, struct.calcsize('<' + f))))[0]; many = lambda f, a: struct.unpack('<' + f, bytes(g.read(a, struct.calcsize('<' + f)))); wr = lambda f, a, v: g.write(a, struct.pack('<' + f, v))
INV = NM['vs_main_inventory']; WE, SH, BL, GR, AR = INV, INV + 0x100, INV + 0x280, INV + 0x540, INV + 0x640; ST, SIA = NM['vs_mainMenu_equipmentStats'], NM['vs_mainMenu_strIntAgi']; stats = lambda: many('64h', ST)
press = lambda b, s=16: g.press(b, vsyncs=3, settle=s)
def picture(n):
    if not pics: return
    g.pause(False); time.sleep(1.5); g.pause()
    try: g.present_screenshot(str(g.out / f'{n}.ppm'), timeout=30)
    except Exception: pass
def say(n, ok, *more):
    global bad; bad += not ok; print(f'{time.time() - T:4.0f}s {n}:', 'ok' if ok else 'WRONG', *more, flush=True)
def give(slot, cls, id_, model):
    k = slot - 1; b = bytearray(g.read(BL, 44)); b[0:4] = bytes([id_, id_, model, cls]); b[42] = b[43] = slot; g.write(BL + 44 * k, b)
    q = bytearray(g.read(GR, 16)); struct.pack_into('<HH', q, 12, slot, slot); g.write(GR + 16 * k, q); w = bytearray(g.read(WE, 32)); w[0:4] = bytes([slot, slot, slot, 0]); w[4:8] = bytes(4); w[8] = 9 + slot; g.write(WE + 32 * k, w)
def top(cmd):
    for _ in range(16):
        if rd('i', NM['vs_battle_submenuStates']) == cmd: return
        press('down', 10)
    raise TimeoutError('top level')
try:
    g.wait_title(timeout=170); g.pause(); g.press('start', vsyncs=4, settle=90)
    for _ in range(2): g.press('circle', vsyncs=3, settle=90)
    g.run(500)
    if what == 'equip':
        give(2, 3, 25, 28); b = BL + 44; g.write(b + 12, bytes([22, 0xFE, 0xFA, 3])); cl, af = (9, -3, 4, 0, -7, 12), (2, 14, -5, 0, 3, -8, 6); g.write(b + 24, struct.pack('6b', *cl)); g.write(b + 32, struct.pack('7b', *af)); g.write(b + 4, struct.pack('<4H', 18000, 90, 9000, 45))
        s = rd('Q', rd('Q', NM['vs_battle_actors']) + 64) + 60; worn = many('16h', s + 0x128 + 0), many('16h', s + 0x148)
        press('triangle', 60); top(3); press('circle', 110); press('circle', 110); press('circle', 110); x = stats(); say('the worn weapon: no comparison', x[63] != 0x5E11); picture('worn')
        for _ in range(8):
            if stats()[63] == 0x5E11: break
            press('down', 24)
        x = stats(); say('another weapon: comparison on', x[63] == 0x5E11); say('compared with the worn class values', x[48:54] == worn[0][:6], x[48:54]); say('and affinity values', x[56:63] == worn[1][:7], x[56:63]); say("shown: the item's own", x[0:6] == tuple(a + b for a, b in zip(x[0:6], (0,) * 6)), x[0:6], x[16:23]); picture('other')
        press('square', 40); picture('page2'); wr('i', NM['pc_enh_compare'], 0); press('up', 24); press('down', 24); say('switched off: as the original', stats()[63] != 0x5E11); wr('i', NM['pc_enh_compare'], 1)
    else:
        slot = int(what[5]); print(g.call('room_goto', zone=47, room=0).get('message')); g.run(700); r = g.state(); print('room', r['zone'], r['room'])
        if slot == 0:
            base, size, made = BL, 44, lambda a: many('6b', a + 24) + many('7b', a + 32) + many('3b', a + 12)
            for k, v in enumerate(((2, 1, 20, 4), (3, 3, 25, 3), (4, 6, 50, 5)), 1):
                give(v[0], v[1], v[2], 1); a = BL + 44 * (v[0] - 1); g.write(a + 42, b'\0'); wr('H', a + 40, v[3]); g.write(a + 24, bytes((i * 7 * k - 9) % 256 for i in range(7))); g.write(a + 32, bytes((20 - i * 5 * k) % 256 for i in range(7))); wr('H', a + 4, 9000 + 2000 * k); g.write(a + 12, bytes([8 + k])); g.write(WE + 32 * (v[0] - 1), bytes(32)); g.write(GR + 16 * (v[0] - 1), bytes(16))
            A, B = 2, 3
        elif slot == 1:
            base, size, made = SH + 4, 48, lambda a: many('6b', a + 20) + many('7b', a + 28) + many('3b', a + 17)[0:0] + many('3b', a + 13)
            for k in range(3):
                s = bytearray(48); s[0] = k + 1; s[4:8] = bytes([127 + 3 * k, 1 + 3 * k, 102 + k, 1]); struct.pack_into('<4H', s, 8, 5000, 50, 4000, 20); s[17] = 5 + 4 * k; s[18] = (3 - 5 * k) % 256
                for i in range(8): s[24 + i] = (i + 5 * k) % 256; s[32 + i] = (4 - 7 * k * (i % 2)) % 256
                s[20] = 3 * k; struct.pack_into('<H', s, 40, 3 + k); s[43] = k + 1; g.write(SH + 48 * k, s)
            A, B = 1, 2
        else:
            base, size, made = AR, 40, lambda a: many('6b', a + 20) + many('7b', a + 28) + many('3b', a + 13)
            for k, fr in enumerate((3, 4, 5), 1):
                a = bytearray(g.read(AR + 40 * (fr - 1), 40)); a[38] = 0; a[39] = 7 + k; struct.pack_into('<H', a, 36, 2 + k)
                for i in range(8): a[20 + i] = (i * 3 * k - 6) % 256; a[28 + i] = (9 - i * 4 * k) % 256
                g.write(AR + 40 * (6 + k), a)
            A, B = 8, 9
        ix = NM['vs_main_inventoryIndices']; shown = lambda: stats()[0:6] + stats()[16:23] + many('3h', SIA)
        press('triangle', 60); top(3); press('circle', 110); press('down', 14); press('circle', 130); picture('setup')
        for _ in range(5): press('down', 14)
        press('circle', 130)
        for _ in range(slot): press('down', 14)
        press('circle', 260); picture('empty')
        av, win, sel = NM['_availableItems'], NM['_itemsListWindow'], NM['_itemsListSelection']
        def choose(i):
            for _ in range(20):
                if g.read(av + g.read(win, 1)[0] + rd('i', sel), 1)[0] == i: return
                press('down', 14)
            raise TimeoutError(f'item {i} is not in the list')
        press('circle', 130); choose(A); g.run(10); say('first item: its own numbers', shown() == made(base + size * (A - 1)), shown()); press('circle', 160)
        press('circle', 130) if stats()[63] != 0x5E11 else None; choose(B); g.run(30); listed = shown(); own = made(base + size * (B - 1)); say('second item: a result, not the item', stats()[63] == 0x5E11 and listed != own, listed); picture('second')
        g.call('input', buttons=['l1'], vsyncs=30); g.run(20); say('L1: the item itself', shown() == own, shown()); g.run(30); say('back to the result', shown() == listed)
        press('circle', 160); g.run(20); say('final preview = list', shown() == listed, shown()); picture('final'); press('start', 110); press('circle', 260); say('item made = list', made(base + size * (A - 1)) == listed, made(base + size * (A - 1)))
    print('all as expected' if not bad else f'{bad} WRONG')
except Exception as x: import traceback; traceback.print_exc(); print(P.log_tail(g, 900)); bad += 1
P.finish(g); sys.exit(bad > 0)
