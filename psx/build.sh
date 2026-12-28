# Builds the enhanced disc in ~/vs/enh from the clean baseline. The baseline itself is never modified.
set -e
. ${VSE:-$HOME/VagrantStoryEnhanced}/tools/env.sh
P=${VSE:-$HOME/VagrantStoryEnhanced}; R=~/vs/rood-reverse; T=${1:-$HOME/vs/enh}
mkdir -p $T/disks; [ -d $T/data ] || cp -al $R/build/data $T/data
python3 $P/psx/tail_inject.py $R $P/psx/enh/floor.s,$P/psx/enh/floor.c,$P/psx/enh/risk.c,$P/psx/enh/chain.S,$P/psx/enh/arts.c,$P/psx/enh/wear.c,$P/psx/enh/hint.c,$P/psx/enh/switch.c,$P/psx/enh/compare.c,$P/psx/enh/craft.c,$P/psx/enh/timing.c,$P/psx/enh/drain.S,$P/psx/enh/camera.c $T/BATTLE.PRG call:getActionCost=enhActionCost site:0x8007a028=enhRingHeld site:0x8007a0b8=enhRingReleased site:0x800c6464=enhTargetText site:0x80084c6c=enhAdjustDp site:0x8008187c=enhFloorEntry site:0x800820a0=enhMagicEntry site:0x800862e4=enhPayActionCost site:0x80078ca0=enhChainAllowed site:0x8009471c=enhTimingLabel call:func_8006E158=enhFollowCamera site:0x8007a10c=enhFirstPerson insert:0x80088730,3=enhPpDrain insert:0x80078b88,5=enhChainWindow
rm -f $T/data/BATTLE/BATTLE.PRG; cp $T/BATTLE.PRG $T/data/BATTLE/BATTLE.PRG
python3 $P/psx/edit_data.py $R/data $T/data $P/psx/enh/config.h $T/BATTLE.PRG.elf
sed '0,/<dummy sectors="907"/s//<dummy sectors="900"/' $R/build/disks/SLUS-01040.xml > $T/disks/SLUS-01040.xml; cd $T
$R/tools/mkpsxiso/mkpsxiso disks/SLUS-01040.xml -y -o disks/SLUS-01040.bin -c disks/SLUS-01040.cue > /dev/null
sha1sum disks/SLUS-01040.bin
