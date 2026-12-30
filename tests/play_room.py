"""Goes from a save state straight into one room and fights what is there, with a picture every PICS steps. usage: LOOK=handheld PICS=5 play_room.py NAME STATE ZONE/ROOM [TURNS]"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import play_lib as L
name, state, room = sys.argv[1:4]; turns = int(sys.argv[4]) if len(sys.argv) > 4 else 20; pics = int(L.os.environ.get('PICS', '5')); L.os.environ['PICS'] = '0'; s = L.Play(name, port=47791, snapshot=state)
try:
    z, r = map(int, room.split('/')); s.g.call('room_goto', zone=z, room=r, enemies=True)
    for _ in range(200):
        s.g.run(6)
        if s.where() == room and s.pos(): break
    s.g.run(60); s.advance(); s.pics = pics; s.picdir = L.HERE / f'pics_{name}'; s.picdir.mkdir(exist_ok=True); s.say('in', s.where(), s.foes())
    s.fight(limit=turns); s.say('over', s.foes())
finally: L.P.finish(s.g)
