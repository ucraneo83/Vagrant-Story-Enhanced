"""Looks at a save state: python lines from the command line with s (Play). usage: play_look.py SNAPSHOT 'code'"""
import sys; import play_lib as L
s = L.Play('look', port=47733, snapshot=sys.argv[1])
try: exec(sys.argv[2])
finally: L.P.finish(s.g)
