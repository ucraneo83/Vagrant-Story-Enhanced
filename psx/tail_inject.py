"""Append new code after BATTLE.PRG without moving anything that already exists.
usage: tail_inject.py REPO SRC[,SRC2...] OUT.PRG hook...      (sources are .c, .s, or .S with preprocessor)
  hook  call:OLD=NEW   repoint every `jal OLD` in the stock program to NEW
        site:ADDR=NEW  repoint the single jal at ADDR to NEW
        insert:ADDR,N=NEW  jal NEW at ADDR; the instruction there moves to the delay slot, the next N-2 become nops
        entry:OLD=NEW  make OLD's first two instructions jump to NEW (whole replacement)"""
import sys, subprocess, struct, os
BASE, END, LIMIT = 0x80068800, 0x800F5924, 0x800F9800
START = 0x800F5930   # END rounded up to 16: our VARIABLES go here, in the 4 KB page that holds only variables of the game
CODE = 0x800F6000    # our CODE, in pages nothing ever writes to: emulators that translate code by page (DuckStation) drop a page's code on every write to it
repo, src, out, hooks = sys.argv[1], [os.path.abspath(x) for x in sys.argv[2].split(',')], os.path.abspath(sys.argv[3]), sys.argv[4:]
repo = os.path.abspath(repo); sys.argv[0] = os.path.abspath(sys.argv[0]); os.chdir(repo); obj, elf, raw = out + '.o', out + '.elf', out + '.raw'
sh = lambda c: subprocess.run(['bash', '-euo', 'pipefail', '-c', c], check=True, stdout=subprocess.PIPE, text=True).stdout
A = 'mipsel-linux-gnu-'
root = os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[0]))) if os.path.isabs(sys.argv[0]) else None
AS = f'{A}as -EL -march=r3000 -mabi=32 -G0'; objs = []
for n, x in enumerate(src):
    o = f'{obj}{n}'; objs.append(o)
    if x.endswith('.s'): sh(f'{AS} -Iinclude -o "{o}" "{x}"')
    elif x.endswith('.S'): sh(f'cpp -x assembler-with-cpp -I "{root}" "{x}" | {AS} -Iinclude -o "{o}" -')
    else:
        inc = f'-I "{root}"' if root else ''
        sh(f'cpp -nostdinc -I include/psx -I src/include -I . {inc} -D LEGACY_GCC -D_LANGUAGE_C "{x}" | tools/old-gcc/2.7.2-psx/cc1 -G0 -O2 -Wall -Wno-unused -quiet '
           f'| tools/python/bin/python3 tools/maspsx/maspsx.py --aspsx-version=2.77 --max-comm-alignment=8 | {AS} -Iinclude -o "{o}" -')
sh(f'{A}ld -EL -r -o "{obj}" ' + ' '.join(f'"{o}"' for o in objs))
def syms(f): return {l.split()[2]: int(l.split()[0], 16) for l in sh(f'{A}nm "{f}"').splitlines() if len(l.split()) == 3}
old = {**syms('build/data/MENU/MAINMENU.PRG.elf'), **syms('build/data/SLUS_010.40.elf'), **syms('build/data/BATTLE/BATTLE.PRG.elf')}
undef = [l.split()[1] for l in sh(f'{A}nm -u "{obj}"').splitlines()]
missing = [u for u in undef if u not in old]; assert not missing, f'unknown symbols {missing}'
ld = out + '.ld'   # game symbols are written as plain numbers so they match the base address form
open(ld, 'w').write(''.join(f'{u} = {old[u]:#x};\n' for u in undef)
    + f'SECTIONS {{ . = {START:#x}; .enhdata : {{ *(.data) *(.rodata*) *(.bss) *(COMMON) . = ALIGN(16); }} . = {CODE:#x}; .enh : {{ *(.text) }} /DISCARD/ : {{ *(*) }} }}')
sh(f'{A}ld -EL -nostdlib --no-warn-rwx-segments --build-id=none -e 0 -T "{ld}" -o "{elf}" "{obj}" && {A}objcopy -O binary -j .enhdata -j .enh --set-section-flags .enhdata=alloc,load,contents "{elf}" "{raw}"')
new = {k: v for k, v in syms(elf).items() if k not in undef}
prg = bytearray(open('data/BATTLE/BATTLE.PRG', 'rb').read()); assert len(prg) == END - BASE
for h in hooks:
    kind, r = h.split(':'); o, n = r.split('='); o, _, cnt = o.partition(','); o, n = int(o, 16) if kind in ('site', 'insert') else old[o], new[n]; assert END <= n < LIMIT
    if kind == 'call':
        w, c = struct.pack('<I', 0x0C000000 | (o >> 2 & 0x3FFFFFF)), 0
        for i in range(0, len(prg), 4):
            if prg[i:i + 4] == w: prg[i:i + 4] = struct.pack('<I', 0x0C000000 | (n >> 2 & 0x3FFFFFF)); c += 1; print(f'  call at {BASE + i:#x} -> {n:#x}')
        assert c, 'no call site found'
    elif kind == 'insert':
        i, cnt = o - BASE, int(cnt); was = struct.unpack_from(f'<{cnt}I', prg, i)
        struct.pack_into(f'<{cnt}I', prg, i, 0x0C000000 | (n >> 2 & 0x3FFFFFF), was[0], *[0] * (cnt - 2)); print(f'  insert at {o:#x} -> {n:#x}, replaced', *(f'{w:08x}' for w in was[1:]))
    elif kind == 'site':
        was = struct.unpack_from('<I', prg, o - BASE)[0]; assert was >> 26 == 3, f'{o:#x} is not a jal'
        struct.pack_into('<I', prg, o - BASE, 0x0C000000 | (n >> 2 & 0x3FFFFFF)); print(f'  jal at {o:#x} -> {n:#x}')
    else:
        prg[o - BASE:o - BASE + 8] = struct.pack('<II', 0x08000000 | (n >> 2 & 0x3FFFFFF), 0); print(f'  {o:#x} jumps to {n:#x}')
sec = int(next(l.split()[3] for l in sh(f'{A}objdump -h "{elf}"').splitlines() if ' .enh ' in l), 16) & 0xFFFFFFFF
assert sec == CODE, f'code linked at {sec:#x}, not {CODE:#x}'
dsec = next(l.split() for l in sh(f'{A}objdump -h "{elf}"').splitlines() if ' .enhdata ' in l); assert int(dsec[3], 16) & 0xFFFFFFFF == START and START + int(dsec[2], 16) <= CODE, f'variables do not fit before the code: {dsec}'
print(f'variables {int(dsec[2], 16)} bytes, {CODE - START - int(dsec[2], 16)} left')
tail = open(raw, 'rb').read(); assert len(tail) > CODE - START; prg += bytes(START - END) + tail
bad = [f'{v:#x} {k}' for k, v in new.items() if k.startswith('enh') and not CODE <= v < LIMIT and any(h.endswith('=' + k) for h in hooks)]; assert not bad, bad
# The file always fills the memory up to the next overlay: 290 sectors, see edit_data.py for the loader and build.sh for the disc
FULL = LIMIT - BASE; assert len(prg) <= FULL, f'{len(prg) - FULL} bytes too many'
used = len(prg); prg += bytes([0x5A if os.environ.get('ENH_FILL') else 0]) * (FULL - len(prg))   # ENH_FILL: test builds only
open(out, 'wb').write(prg)
for k, v in new.items():
    if END <= v < LIMIT: print(f'  {v:#x} {k}')
print(f'added {len(tail)} bytes, {FULL - used} left')
