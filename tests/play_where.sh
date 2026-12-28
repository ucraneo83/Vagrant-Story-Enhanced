#!/bin/bash
# the end of a run in short, and the map of the place where it stopped. usage: play_where.sh NAME
cd ${VSE:-$HOME/VagrantStoryEnhanced}/tests; f=$(ls -t ~/vs/play/states/$1_* | head -1); echo "$f"; timeout 60 nice -n 19 python3 play_map.py "$f" 2>&1 | cut -c1-900
