# usage: play.sh NAME STATE SCENE.lua [BUILD_DIR]   runs one scenario; prints its log, makes a contact sheet
P=${VSE:-$HOME/VagrantStoryEnhanced}; o=~/vs/runs/$1; b=${4:-$HOME/vs/rood-reverse/build}; rm -rf $o; mkdir -p $o/home; [ -n "${VS_CARD:-}" ] && cp "$VS_CARD" $o/home/memcard1.mcd
VS_OUT=$o VS_STATE=$2 VS_SCENE=$3 timeout ${LIMIT:-70} ~/vs/redux/squashfs-root/AppRun -no-ui -run -noupdate -softgpu -fastboot -portable $o/home \
  -bios $P/bios/scph1001-us.bin -iso $b/disks/SLUS-01040.cue ${VS_FLAGS:-} -dofile $P/tests/play.lua > $o/log.txt 2>&1
echo "$1 exit=$?"; grep -aE "^@|^load|^DONE|SCENE ERROR|NEVER|rror|Unrecov" $o/log.txt | grep -v pw.conf | grep -v "@.* shot" | cut -c1-${W:-200} | head -${N:-60}
ls $o/f*.raw >/dev/null 2>&1 && ~/vs/rood-reverse/tools/python/bin/python3 $P/tests/sheet.py $P/tests/shots_$1.png $o
