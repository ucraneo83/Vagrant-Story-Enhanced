# usage: full_route.sh NAME BUILD_DIR SCENE   new game -> first enemy -> SCENE, all on that disc (states hold program code, so never mix discs)
P=${VSE:-$HOME/VagrantStoryEnhanced}; n=$1 b=$2; o=~/vs/runs/$n-boot; rm -rf $o; mkdir -p $o/home
VS_OUT=$o timeout 80 ~/vs/redux/squashfs-root/AppRun -no-ui -run -noupdate -softgpu -fastboot -portable $o/home -bios $P/bios/scph1001-us.bin \
  -iso $b/disks/SLUS-01040.cue -dofile $P/tests/mkstate.lua > $o/log.txt 2>&1
bash $P/tests/play.sh $n-walk $o/start.sst $P/tests/scene_explore.lua $b | grep -E "ENEMY|ERROR|exit"
LIMIT=${LIMIT:-60} bash $P/tests/play.sh $n $HOME/vs/runs/$n-walk/enemy.sst $3 $b
