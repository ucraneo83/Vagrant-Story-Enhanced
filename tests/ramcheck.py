"""Which program sits in memory? Compares a RAM dump with the built files. usage: ramcheck.py RUN_DIR BUILD_DATA"""
import sys, os
ram = open(sys.argv[1] + '/ram.bin', 'rb').read(); d = sys.argv[2]
for f, a in (('SLUS_010.40', None), ('TITLE/TITLE.PRG', 0x68800), ('BATTLE/BATTLE.PRG', 0x68800), ('BATTLE/INITBTL.PRG', 0xF9800)):
    b = open(f'{d}/{f}', 'rb').read()
    if a is None: a, b = 0x10000, b[0x800:]
    b = b[:len(ram) - a]; same = sum(x == y for x, y in zip(b, ram[a:a + len(b)]))
    print(f'{os.path.basename(sys.argv[1])}: {f:20} {100 * same / len(b):5.1f}% of bytes in place')
