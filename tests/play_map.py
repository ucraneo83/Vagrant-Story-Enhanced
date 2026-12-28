"""Draws the floor of the room in a save state (heights of the tiles in eighths of a tile, ## closed) with doors, locks, foes, gimmicks. usage: play_map.py SNAPSHOT"""
import sys; import play_lib as L
s = L.Play('map', port=47733, snapshot=sys.argv[1])
try:
    k = s.where(); g = s.geo(); print(k, L.GRAPH[k]['name'], g['w'], g['h'], 'step', s.step(), 'pos', s.pos(), 'doors', s.doors(k)); print('locks', g['locks']); print('things', g['trig'][:20])
    print('crates', g['things']); print('actors', s.st()['actors']); print('foes', [{q: a.get(q) for q in ('id', 'unk18', 'subType', 'currentHP', 'defeated', 'flags30', 'unk34', 'unk40')} for a in s.foes()])
    print('free', [(d['to'], bool(s.path([(d['x'], d['z'])], g))) for d in s.doors(k)])
    for z in range(g['h']): print(f'{z:3}', ' '.join(''.join('##' if (f := g['fl'][(z * 4 + 2) * g['W'] + x * 4 + 2]) is None else f'{-f // 16:2}') + {5: '|'}.get(g['s3'][z * g['w'] + x] >> 10 & 7, '~' if g['s3'][z * g['w'] + x] >> 17 & 1 else ' ') for x in range(g['w'])))
finally: L.P.finish(s.g)
