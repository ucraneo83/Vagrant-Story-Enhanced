# Builds the Windows version from a clean pinned rood-boi plus our changes (pc/) and puts it in the play folder.
. ${VSE:-$HOME/VagrantStoryEnhanced}/tools/pc/source.sh; . $P/tools/pc_env.sh; cd ~/vs/pc/rood-boi; exec 9> ~/vs/pc/build_win.lock; flock 9
nice -n 10 taskset -c 0-1 python3 pc/tools/build_boot.py --target windows --nrd off > ~/vs/pc/build.log 2>&1 || { echo "BUILD FAILED"; grep -nE "error|Error" ~/vs/pc/build.log | head -20; tail -5 ~/vs/pc/build.log; exit 1; }
E=pc/build/win64/rood.exe; nm $E > ~/vs/pc/nm.txt 2>/dev/null || x86_64-w64-mingw32-nm $E > ~/vs/pc/nm.txt
mkdir -p $P/game/PC-tests; cp ~/vs/pc/nm.txt $P/game/PC-tests/nm.txt; python3 -I $P/tools/pc/package.py windows $P/game/PC || { echo "BUILD FAILED: could not install"; exit 1; }
echo "built $(date +%T) $(sha1sum < $P/game/PC/rood.exe | cut -c1-8)"
