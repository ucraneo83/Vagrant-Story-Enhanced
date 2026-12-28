"""What a scene that does not end is waiting for: the script, and the instructions round each thread. usage (WSL): play_wait.py SNAPSHOT"""
import sys, json, pathlib; import play_lib as L
s = L.Play('wait', port=47755, snapshot=sys.argv[1]); D = sorted((pathlib.Path.home() / 'vs/pc/tests/content').glob('*/v1/events'))[0]
try:
    src, evt = s.u('vs_event_eventSource', 2), s.u('_evtFile', 2); z, r = map(int, s.where().split('/')); T = [s.u(L.NM['vs_event_threadCursors'] + 8 * i, 8) for i in range(4)]; buf = s.u('vs_event_scriptBuffer', 8); dsec = s.u('_mpdRoomDoorSection', 8)
    print('phase', s.u('vs_event_playbackPhase', 1), 'source', src, 'event', evt, 'room', s.where(), 'step', s.step(), 'threads', [hex(x) for x in T])
    names = [f'evt-{evt:04}', f'room-{z:03}-{r:02}'] + ([f'door-{z:03}-{r:02}-{evt}'] if src == 2 else []); base = buf; pick = names[1] if src == 1 else names[0]
    if src == 2: pick = names[2]; base = dsec + s.i(dsec + 2 * evt, 2)
    I = json.loads((D / f'{pick}.json').read_text())['script']['instructions']; print('script', pick)
    for t, a in enumerate(T):
        if not a: continue
        o = a - base; j = max((k for k, i in enumerate(I) if int(i['id'][1:], 16) <= o), default=0); print('THREAD', t, 'at', hex(o))
        for i in I[max(0, j - 7):j + 4]: print('  ', '>>' if i is I[j] else '  ', i['id'], i['op'], str({k: v for k, v in i.items() if k not in ('id', 'op')})[:150])
    print('actors', [(q['actor']['id'], 'model', q['actor']['unk18'], 'hp', q['actor']['currentHP'], (q['object']['x'], q['object']['y'], q['object']['z']), 'anim', q['object']['animationId'], q['object']['frame'], hex(q['object']['flags8']), hex(q['object']['flagsC'])) for q in s.g.call('battle_state')['actors'] if q.get('actor') and q['actor'].get('id') is not None])
finally: L.P.finish(s.g)
