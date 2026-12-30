# One push of the stick is one line (STANDARDS.md, 30 December 2026): the program's own pc_controller_mask on a stick that is pushed, trembles at the threshold and comes back. usage (WSL, seconds): stick_test.sh [ROOD_BOI_DIR]
R=${1:-$HOME/vs/pc/rood-boi}; T=$(mktemp -d); cat > $T/t.c <<'C'
#include "boot_controller.h"
#include <stdlib.h>
static int pushes(const short* v, int n, int axis, int key_from, int key_to) { int was = 0, count = 0; for (int i = 0; i < n; i++) { PcControllerState s = { 0 }; s.axes[axis] = v[i]; int now = (pc_controller_mask(&s) & 0xF000) != 0 || (i >= key_from && i < key_to); count += now && !was; was = now; } return count; }
int main(void)
{
    static const short tremble[] = { 0, 4000, 11000, 12500, 11800, 12300, 11500, 13000, 20000, 32000, 30000, 12200, 11900, 12100, 9000, 7500, 3000, 0, 0 }, twice[] = { 0, 20000, 32000, 5000, 0, 20000, 0 }; short up[19]; int bad = 0; srand(3);
    for (int i = 0; i < 19; i++) up[i] = (short)-tremble[i];
#define IS(what, got, want) (bad += (got) != (want), printf("%s: %d %s\n", what, got, (got) == (want) ? "ok" : "WRONG"))
    IS("down, trembling", pushes(tremble, 19, 1, 0, 0), 1); IS("up, trembling", pushes(up, 19, 1, 0, 0), 1); IS("right, trembling", pushes(tremble, 19, 0, 0, 0), 1); IS("left, trembling", pushes(up, 19, 0, 0, 0), 1); IS("two pushes", pushes(twice, 7, 1, 0, 0), 2); IS("a key sent along, a little later and longer", pushes(tremble, 19, 1, 5, 17), 1);
    short rest[400]; for (int i = 0; i < 400; i++) rest[i] = (short)(rand() % 12000 - 6000); IS("a stick that never rests in the middle", pushes(rest, 400, 1, 0, 0), 0);
    puts(bad ? "WRONG" : "all as expected"); return bad != 0;
}
C
gcc -std=gnu2x -I$R/pc/src -I$R/pc/third_party/SDL3/include $T/t.c $R/pc/src/boot_controller.c -o $T/t && $T/t; r=$?; rm -rf $T; exit $r
