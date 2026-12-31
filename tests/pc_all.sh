# Every no-graphics test of the PC version on the Linux build, four games at a time (two to four minutes). usage (WSL): pc_all.sh
T=${VSE:-$HOME/VagrantStoryEnhanced}/tests; O=~/vs/pc/tests; mkdir -p $O/log; cd $O; rm -f $O/log/*; C=$O/card.mcd; [ -f $C ] || cp $T/../game/PC-card-copy.mcd $C; nm ~/vs/pc/rood-boi/pc/build/boot64/rood_battle_probe > $O/nm.txt; export PYTHONDONTWRITEBYTECODE=1
cat > $O/jobs <<X
equal python3 -u $T/pc_equal.py $C $HOME/vs/pc/cases 47901
switch python3 -u $T/pc_switch.py $C 47902
equip python3 -u $T/pc_gear.py $C 47903 equip
blades python3 -u $T/pc_gear.py $C 47904 craft0
shields python3 -u $T/pc_gear.py $C 47905 craft1
armor python3 -u $T/pc_gear.py $C 47906 craft2
pp_off python3 -u $T/pc_rules.py pp $C 47907 0
pp_on python3 -u $T/pc_rules.py pp $C 47908 1
menus python3 -u $T/pc_menus.py $C 47909 null
camera python3 -u $T/pc_camera.py $C 47911
save python3 -u $T/pc_save.py $C 47931
extras python3 -u $T/pc_plugins.py $C 47941
look python3 -u $T/pc_look.py 47910
same python3 -u $T/pc_rules.py chain $C 47951 1 6 same
chain python3 -u $T/pc_chain.py $C 8 10
resume python3 -u $T/pc_resume.py 47961
god_off python3 -u $T/pc_god.py $C 47971 $HOME/vs/pc/cases 0
god_on python3 -u $T/pc_god.py $C 47972 $HOME/vs/pc/cases 1
disc python3 -I $T/disc_test.py
discwin bash $T/disc_window_test.sh
stick bash $T/stick_test.sh
pad bash $T/pad_panel_test.sh
panel bash $T/panel_test.sh panel_pics
wide43 python3 -u $T/pc_wide.py $C 47981 4:3
wide1610 python3 -u $T/pc_wide.py $C 47983 16:10
wide169 python3 -u $T/pc_wide.py $C 47982 16:9
X
xargs -P ${JOBS:-4} -L 1 bash -c 'n=$0; timeout ${LIMIT:-100} "$@" > log/$n 2>&1; echo $? >> log/$n' < $O/jobs
for f in equal switch equip blades shields armor pp_off pp_on menus camera save extras same look chain resume god_off god_on disc discwin stick pad panel wide43 wide1610 wide169; do echo "[$f] $(grep -E "all as expected|all correct|WRONG|CHECK|STOPPED|Error|lost|switching|did not start" log/$f | cut -c1-230 | tail -4 | tr '\n' ' ')"; done
