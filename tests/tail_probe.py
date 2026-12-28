"""Did the injected code run? Reads the probe from RAM dumps. usage: tail_probe.py RUN_DIR..."""
import struct, sys, re
for d in sys.argv[1:]:
    r = open(d + '/ram.bin', 'rb').read(); i = r.find(struct.pack('<I', 0x454E4831), 0xF5924, 0xF9800)
    gap = lambda a: sum(b != 0 for b in r[a:0xF9800])
    print(d.split('/')[-1], 'no probe, nonzero bytes in free space: %d' % gap(0xF5924) if i < 0 else
          'probe at %#x ran %d times, nonzero bytes after it: %d' % (0x80000000 + i, struct.unpack_from('<I', r, i + 4)[0], gap(i + 8)))
