#!/bin/bash
# one stretch of the playthrough in short: play_run.sh NAME SNAPSHOT_PATTERN [SECONDS]   (the newest state that matches)
cd ${VSE:-$HOME/VagrantStoryEnhanced}/tests; f=$(ls -t ~/vs/play/states/$2 | head -1); echo "from $f"; timeout $((${3:-85} + 90)) nice -n 19 python3 play_story.py $1 $f ${3:-85} 2>&1 | grep -vE "looking for|not open yet|no hit|^ +File|\^\^|\] fight|won after" | tail -${4:-45} | cut -c1-190
