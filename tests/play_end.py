"""From a save state at the last fight to the title screen. usage (WSL): play_end.py SNAPSHOT [SECONDS]"""
import sys; import play_lib as L
s = L.Play('ending', port=47781, snapshot=sys.argv[1]); s.strong(True); s.ending = 1
try: print('title screen reached' if s.finale(float(sys.argv[2]) if len(sys.argv) > 2 else 600) else 'the title screen did not come')
finally: L.P.finish(s.g)
