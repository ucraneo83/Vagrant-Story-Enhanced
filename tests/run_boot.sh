# usage: run_boot.sh TAG FRAMES SHOT_EVERY KEYS NAME=BUILD_DIR...   boots each disc in parallel
# (BUILD_DIR holds disks/ and data/), then makes a contact sheet and reports what is in memory
P=${VSE:-$HOME/VagrantStoryEnhanced}; TAG=$1 FR=$2 EV=$3 KEYS=$4; shift 4
s=$(date +%s); dirs=()
for d in "$@"; do n=${d%%=*} b=${d#*=}; o=~/vs/runs/$TAG-$n; rm -rf $o; mkdir -p $o/home; dirs+=($o)
  ( VS_OUT=$o VS_FRAMES=$FR VS_SHOT=$EV VS_KEYS=$KEYS timeout ${LIMIT:-100} ~/vs/redux/squashfs-root/AppRun -no-ui -run -noupdate -softgpu -fastboot \
      -portable $o/home -bios $P/bios/scph1001-us.bin -iso $b/disks/SLUS-01040.cue -dofile $P/tests/boot.lua > $o/log.txt 2>&1
    echo "$n exit=$? shots=$(ls $o/f*.raw 2>/dev/null | wc -l) $(grep -aE '^DONE|Unrecoverable|Program counter' $o/log.txt | tr '\n' ' ')" ) &
done; wait; echo "took $(( $(date +%s)-s ))s"
~/vs/rood-reverse/tools/python/bin/python3 $P/tests/sheet.py $P/tests/shots_$TAG.png "${dirs[@]}"
for d in "$@"; do n=${d%%=*}; [ -f ~/vs/runs/$TAG-$n/ram.bin ] && python3 $P/tests/ramcheck.py ~/vs/runs/$TAG-$n ${d#*=}/data | grep -E "BATTLE.PRG|TITLE"; done
