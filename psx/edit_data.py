"""Same-size data edits outside BATTLE.PRG. usage: edit_data.py STOCK_DATA_DIR OUT_DATA_DIR config.h BATTLE.PRG.elf"""
import sys, os, re, subprocess
src, out = sys.argv[1:3]; cfg = open(sys.argv[3]).read()
nums = lambda n: [int(x) for x in re.search(rf'#define {n} (.*)', cfg)[1].split(',')]
def save(rel, b):
    p = f'{out}/{rel}'
    if os.path.exists(p): os.remove(p)            # the build tree is hard-linked to the baseline: never write in place
    open(p, 'wb').write(b)
# Ashley's Break Art prices, in the unused last byte of each name
new, old = nums('ENH_ART_COSTS'), nums('ENH_ART_STOCK_COSTS')
b = bytearray(open(f'{src}/SLUS_010.40', 'rb').read()); TABLE = 0x8004B9DC - 0x80010000 + 0x800
for a in range(184, 224):
    o = TABLE + 52 * a; name = b[o + 28:o + 52]
    assert b[o] == a and b[o + 2] >> 1 & 7 == 3 and b[o + 3] == old[(a - 184) % 4], f'unexpected data for art {a}'
    assert 0xE7 in name[:23] and name[23] == 0, f'name of art {a} uses its last byte: {name.hex()}'
    b[o + 51] = new[(a - 184) % 4]
# The battle program starts 7 sectors earlier on the disc and is 290 sectors long instead of 283 (loadBattlePrg)
def word(addr, was, new):
    o = addr - 0x80010000 + 0x800; assert b[o:o + 4] == was.to_bytes(4, 'little'), hex(addr); b[o:o + 4] = new.to_bytes(4, 'little')
word(0x80041E50, 0x3C030008, 0x3C030009)          # lui v1, size high: 0x8D800 -> 0x91000
word(0x80041E54, 0x3463D800, 0x34631000)          # ori v1, size low
word(0x80041E5C, 0x2402044C, 0x24020445)          # li v0, sector: 1100 -> 1093
if re.search(r'#define ENH_CAMERA 1\b', cfg):   # the right stick no longer counts as an R3 press (ori v0,v0,0x400 -> 0)
    for at in (0x80043A8C, 0x80043AA8, 0x80043ACC, 0x80043AE8): word(at, 0x34420400, 0x34420000)
save('SLUS_010.40', b)
# Break Arts menu: show that byte instead of the shared price (lbu a0,3(v0) -> lbu a0,51(v0))
m = bytearray(open(f'{src}/MENU/MENU1.PRG', 'rb').read()); o = 0x80102898 - 0x80102800
assert m[o:o + 4] == bytes.fromhex('03004490'), 'unexpected menu code'
m[o] = 51; save('MENU/MENU1.PRG', m)
print('  40 Break Art prices for Ashley:', new)
# Equip lists: calls that now go to compare.c (address in the menu, stock target, our function)
sym = {l.split()[2]: int(l.split()[0], 16) & 0xFFFFFFFF for l in subprocess.run(['mipsel-linux-gnu-nm', sys.argv[4]], check=True, capture_output=True, text=True).stdout.splitlines() if len(l.split()) == 3}
jal = lambda a: (0x0C000000 | a >> 2 & 0x3FFFFFF).to_bytes(4, 'little')
for rel, base, calls in (('MENU/MENU3.PRG', 0x80102800, ((0x80107468, 0x800FD270, 'enhListWeapon'), (0x8010797C, 0x800FD5A0, 'enhListShield'), (0x80107EBC, 0x800FD700, 'enhListArmor'), (0x8010700C, 0x80106BB4, 'enhListAccessory'))),
                         ('MENU/MAINMENU.PRG', 0x800F9800, ((0x800FC01C, 0x800FFE70, 'enhNoteRangeRisk'), (0x800FC048, 0x800FFE70, 'enhDrawRangeRisk'), (0x800FC18C, 0x800FFE20, 'enhDrawTotal'), (0x800FD4B8, 0x800FBD28, 'enhPlainItem'), (0x800FD56C, 0x800FBD28, 'enhPlainItem'))),
                         ('MENU/MENUC.PRG', 0x80102800, ((0x80107DC0, 0x800FD404, 'enhCraftBlade'), (0x80108DB4, 0x801087E4, 'enhCraftShield'), (0x80109CD4, 0x800FD700, 'enhCraftArmor'),
                             (0x80107A80, 0x800FBD0C, 'enhBladeResult'), (0x80108A74, 0x801087E4, 'enhShieldResult'), (0x80109970, 0x800FBD28, 'enhArmorResult'), (0x8010375C, 0x800FFC04, 'enhCraftText')))):
    m = bytearray(open(f'{src}/{rel}', 'rb').read())
    for at, stock, ours in calls:
        o = at - base; assert m[o:o + 4] == jal(stock), f'{rel} {at:#x}'; m[o:o + 4] = jal(sym[ours])
    if rel.endswith('MAINMENU.PRG'):   # difference column: "enabled pages == 7" becomes "enhPages() == 7"
        o = 0x800FB51C - base; assert m[o:o + 12] == b''.join(x.to_bytes(4, 'little') for x in (0x3C028010, 0x90432544, 0x24020007))
        m[o:o + 12] = jal(sym['enhPages']) + bytes(4) + (0x24030007).to_bytes(4, 'little')
    save(rel, m)
print('  equip lists and workshop: 16 menu calls redirected')
