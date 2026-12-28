#!/bin/bash
# ends the run NAME (its script and its own game only)
p=$(pgrep -f "^python3 play_story.py $1 "); for i in $p; do c=$(pgrep -P $i); kill $i; sleep 1; for j in $c; do kill $j 2>/dev/null; done; done; sleep 1; pgrep -fc "^python3 play_story.py $1 "
