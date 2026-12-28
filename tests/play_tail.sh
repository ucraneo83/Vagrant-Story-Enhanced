#!/bin/bash
# the last steps of a run in short: play_tail.sh NAME [LINES] [WAIT]
sleep ${3:-0}; grep -vE "blocked|no hit|fight|won after|looking for|not open|gap |foes left" ~/vs/play/$1.log | tail -${2:-30} | cut -c1-165; pgrep -fc "^python3 play_story.py $1 "
