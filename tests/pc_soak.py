"""rood-boi's random play (pc/tests/soak.py) with the game's state printed when Ashley stops responding. usage (WSL): pc_soak.py [KEY=VALUE,...|-] soak.py options"""
import os, sys, pathlib, json; R = pathlib.Path.home() / 'vs/pc/rood-boi'; sys.path[:0] = [str(R / 'pc/tests'), str(R / 'pc/tools')]
os.environ.setdefault('ROOD_RENDERER', 'null'); os.environ.setdefault('ROOD_AUDIO', 'none'); os.environ.setdefault('ROOD_BINARY', str(R / 'pc/build/boot64/rood_battle_probe'))
if sys.argv[1] != '-': f = pathlib.Path(f'/tmp/soakcfg{os.getpid()}'); f.write_text(sys.argv[1].replace(',', '\n').replace('=', ' ') + '\n'); os.environ['ROOD_SETTINGS'] = str(f)
import soak; old = soak.Soak.recover
def recover(self):
    ok = old(self)
    if not ok:
        g = self.game; v = {}
        for n in ('vs_battle_execMode', 'vs_battle_menuState.currentMenu', 'vs_battle_execPhase', '_cameraMode', 'vs_battle_screenTransitionStep', 'vs_event_playbackPhase', 'vs_battle_textBoxes[7].state', 'vs_field_isMenuRequestQueued', 'vs_main_buttonsState', 'vs_main_buttonsPreviousState', 'vs_battle_shortcutHudAnimationStep', 'vs_field_isInteractionPaused'):
            try: v[n] = g.value(n)
            except Exception as x: v[n] = str(x)[:60]
        try: v['slots'] = {k: q for k, q in g.call('weapon_slots').items() if k in ('loading', 'field_mode', 'overlay', 'msg', 'menu_reload', 'weapon_drawn', 'equipped')}
        except Exception as x: v['slots'] = str(x)[:80]
        try: v['actor'] = [a for a in g.call('battle_state')['actors'] if a.get('actor', {}).get('id') == 0][:1]
        except Exception as x: v['actor'] = str(x)[:80]
        sub = lambda: [g.value(f'vs_battle_submenuStates[{i}]') for i in range(16)]; items = lambda: [] if not g.value('vs_battle_menuItems') else [(i, g.value(f'vs_battle_menuItems[{i}].state'), g.value(f'vs_battle_menuItems[{i}].x')) for i in range(41) if g.value(f'vs_battle_menuItems[{i}].state')]
        print('menus', sub(), 'rows', items(), 'object slots', [g.value(f'vs_battle_objectDataSlots[{i}].dataType') for i in range(4)], 'inventory', bytes(g.data('vs_main_inventory', 32)).hex(), flush=True)
        for b in ('cross', 'circle', 'triangle', 'square', 'up', 'down', 'left', 'right', 'start', 'select', 'cross', 'cross', 'triangle', 'cross', 'cross', 'cross', 'triangle', 'cross', 'circle', 'cross', 'cross'):
            a = sub(); g.press(b, vsyncs=3, settle=90); print(b, sub()[:9] if sub() != a else 'no change', 'mode', g.value('vs_battle_execMode'), 'menu', g.value('vs_battle_menuState.currentMenu'), [(i, x) for i, st, x in items() if x < 320], flush=True)
        print('Ashley walks again after closing the menu:', any(self.responds() for _ in range(4)), flush=True)
        print('STATE', json.dumps(v)[:1800], 'recent', self.recent, flush=True)
    return ok
soak.Soak.recover = recover; sys.argv = ['soak.py'] + sys.argv[2:]; soak.main()
