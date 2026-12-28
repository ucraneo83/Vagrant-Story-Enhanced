# Runs every machine-code proof on the current build, in parallel
export PYTHONDONTWRITEBYTECODE=1; P=${VSE:-$HOME/VagrantStoryEnhanced}; . $P/tools/env.sh; R=~/vs/states/ram.bin; E=~/vs/enh/BATTLE.PRG; s=${1:-1}; o=$(mktemp -d)
python3 $P/tests/test_floor.py $R $E 1500 $s > $o/floor 2>&1 & python3 $P/tests/test_risk.py $R $E 250 $s > $o/risk 2>&1 & python3 $P/tests/test_chain.py $R $E 80093e64 > $o/chain 2>&1 &
python3 $P/tests/test_magic.py $R $E $s > $o/magic 2>&1 & python3 $P/tests/test_hint.py $R $E $s > $o/hint 2>&1 & python3 $P/tests/test_arts.py $R ~/vs/enh $s > $o/arts 2>&1 & python3 $P/tests/test_timing.py $R $E $(mipsel-linux-gnu-nm $E.elf | awk '/ enhActionCost$/{print $1}') $s > $o/timing 2>&1 & python3 $P/tests/test_wear.py $R $E $s > $o/wear 2>&1 & [ -f $P/tests/test_pp.py ] && python3 $P/tests/test_pp.py $R ~/vs/enh $s > $o/pp 2>&1 & wait
for f in $o/*; do echo "[$(basename $f)] $(grep -E 'correct|BAD|Error|error' $f | cut -c1-170)"; done; rm -r $o
