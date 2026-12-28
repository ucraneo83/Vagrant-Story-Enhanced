"""usage: bosses.py RAM DATA_DIR LBAS_H   lists strong or unique enemies with their rooms"""
import sys, os, io, contextlib, struct, re
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); a = sys.argv[1:4]; sys.argv = ['x'] + a + ['/dev/null']
g = {'__name__': 'x', '__file__': here + '/survey.py'}
with contextlib.redirect_stdout(io.StringIO()): exec(open(here + '/survey.py').read(), g)
E, spawn, rooms = g['E'], g['spawn'], g['rooms']
if __name__ == '__main__':
    for (z, i), e in sorted(E.items(), key=lambda x: x[0]):
        if e['maxhp'] >= 230 or spawn[z, i] == 1 and e['maxhp'] >= 150:
            at = [r for r, l in rooms[z].items() if i in l]; L = [l for l in e['l'] if l['hp'][1] > 0]
            print(f"{z:3}/{','.join(map(str, at[:4])):8} rec {i:2} {e['name'].replace(' 6', ' '):20} x{spawn[z,i]:2} hp {e['maxhp']:4} str {e['str']:3} agi {e['agi']:3} class {e['cls']} parts {len(L)} aff-res max {max(max(l['aff'][:7]) for l in L):4} phys {min(l['aff'][0] for l in L):4}..{max(l['aff'][0] for l in L):3}")
