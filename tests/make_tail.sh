# Safe-method test: stock program untouched, new code only in the free space at the end
. ${VSE:-$HOME/VagrantStoryEnhanced}/tools/env.sh
P=${VSE:-$HOME/VagrantStoryEnhanced}; R=~/vs/rood-reverse; T=~/vs/tail
mkdir -p $T/disks && [ -d $T/data ] || cp -al $R/build/data $T/data
python3 $P/psx/tail_inject.py $R $P/psx/probe.c $T/BATTLE.PRG call:func_800CA2DC=enhHud || exit 1
rm -f $T/data/BATTLE/BATTLE.PRG && cp $T/BATTLE.PRG $T/data/BATTLE/BATTLE.PRG
cp $R/build/disks/SLUS-01040.xml $T/disks/; cd $T && $R/tools/mkpsxiso/mkpsxiso disks/SLUS-01040.xml -y -o disks/SLUS-01040.bin -c disks/SLUS-01040.cue >/dev/null; echo "tail iso exit=$?"
cmp -l disks/SLUS-01040.bin $R/disks/SLUS-01040.bin | awk '{s=int(($1-1)/2352); if(s!=p){n++;p=s}} END{print NR" bytes differ from the original, in "n" sectors"}'
sha1sum $R/data/BATTLE/BATTLE.PRG $R/build/disks/SLUS-01040.bin
