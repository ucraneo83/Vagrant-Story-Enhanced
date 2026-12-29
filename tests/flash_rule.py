"""The rule of pc/flash_level.frag by calculation, without the game: what is left of a flicker of the whole picture at each speed. It fails when three flashes a second or more get through.
usage (numpy): flash_rule.py      (figures only: whether ordinary play looks normal must be filmed in the game, pc_flashplay.py; a calculation alone was wrong once)"""
import sys, numpy as np
def step(shown, a, want, dt=1 / 60, rate=.35, quick=1.5):
    calm = np.minimum(np.maximum(a, 0) + dt, 2); most, dark = want.max(1), shown.max(1); falls = (want < shown * .9 - .01).any(1); jumps = (want > shown + quick * dt + .05).any(1); modest = most < .45
    goes_on = (a < 0) & ~falls & modest; begins = (a >= 0) & (calm >= .9) & (dark < .05) & (most >= .05) & modest; smooth = ~goes_on & ~begins & ~falls & ~jumps & ((a < 0) | (calm >= .4))
    allowed = np.where((goes_on | begins)[:, None], np.maximum(want, shown + rate * dt), np.where(smooth[:, None], shown + quick * dt, shown + rate * dt)); held = ~smooth & (want > allowed + .02).any(1)
    return np.minimum(want, allowed), np.where(begins, -1, np.where(goes_on, np.where(a + dt < 0, a + dt, 1), np.where(falls, 0, np.where(held, np.minimum(calm, .4 - dt), calm))))
def flashes(x):   # pairs of opposite swings of 10 % or more in linear light
    n = d = 0; a = b = x[0]
    for v in x:
        a, b = min(a, v), max(b, v)
        if v - a >= .1 and d <= 0: n += 1; d = 1; a = b = v
        elif b - v >= .1 and d >= 0: n += 1; d = -1; a = b = v
    return n / 2
if __name__ == '__main__':
    bad = 0; speeds = (1, 1.5, 2, 3, 5, 7, 10, 15)
    for kind in ('sudden', 'gradual'):
        for lo, hi in ((0, 1), (.2, .8), (.02, .44), (0, .3)):
            row = []
            for hz in speeds:
                shown, a, o = np.full((1, 3), lo, float), np.ones(1), []
                for t in range(420):
                    k = int(t * hz / 30) % 2 if kind == 'sudden' else .5 - .5 * np.cos(2 * np.pi * hz * t / 60); shown, a = step(shown, a, np.full((1, 3), lo + (hi - lo) * k)); o.append(shown[0, 0])
                f = flashes([v ** 2.2 for v in o[120:]]) / 5; bad += f >= 2.5; row.append(f'{hz}: {max(o[120:]) - min(o[120:]):.2f} ({f:.1f})')
            print(f'{kind} {lo}-{hi}   times a second: swing left (flashes a second)  ' + '  '.join(row))
    print('WRONG' if bad else 'flicker is held'); sys.exit(bool(bad))
