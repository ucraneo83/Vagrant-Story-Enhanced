# Sourced by the builds: brings ~/vs/pc/rood-boi to "pinned commit + our changes (pc/)". Only files that differ are touched.
P=${VSE:-$HOME/VagrantStoryEnhanced}; cd ~/vs/pc/rood-boi || exit 1
git switch -q enhanced 2>/dev/null || git switch -q -c enhanced
mkdir -p ~/vs/tmp; export TMPDIR=~/vs/tmp # (/tmp is held in memory)
T=$(mktemp -d); git archive HEAD | tar x -C $T; python3 -I $P/pc/apply.py $T || exit 1
rsync -rlc --out-format='  changed %n' $T/ ./ ; rm -rf $T
