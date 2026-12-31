# panel_test.sh OUT_DIR   the settings panel with the program's real settings, no game, no disc (WSL, about 40 s, no ticket)
mkdir -p ~/vs/tmp; export TMPDIR=~/vs/tmp # (/tmp is held in memory)
set -e; H=$(cd "$(dirname "$0")/.." && pwd); D=$(mkdir -p "$1" && cd "$1" && pwd); R=~/vs/pc/rood-boi; O=$(mktemp -d); T=$(mktemp -d); trap "rm -rf $O $T" EXIT; git -C $R archive HEAD | tar x -C $T; python3 -I $H/pc/apply.py $T > /dev/null; cd $T/pc
F="-Isrc -Itests -Ithird_party/SDL3/include -O1 -Wall -Wextra -fsanitize=address,undefined"; cp $H/tests/panel_test.c tests/; cp $H/pc/enh_panel.[ch] src/
for c in src/ui/option_actions.c src/ui/option_style.c src/display_confirm.c src/cursor_autohide.c src/antialias.c src/camera_stick.c src/boot_controller.c src/enh_panel.c tests/panel_test.c; do gcc -std=gnu2x $F -c $c -o $O/$(basename $c .c).o & done
for c in src/ui/ui_settings.cpp src/ui/option_pages.cpp src/ui/ui_tint.cpp tests/ui_settings_stubs.cpp; do g++ -std=c++17 $F -c $c -o $O/$(basename $c .cpp).o & done; wait; for c in ui_settings option_pages enh_panel panel_test; do [ -f $O/$c.o ] || { echo "$c does not compile"; exit 1; }; done
g++ -fsanitize=address,undefined $O/*.o -lm -o $O/t && ASAN_OPTIONS=detect_leaks=0 $O/t "$D"; e=$?; rm -rf $O $T; exit $e
