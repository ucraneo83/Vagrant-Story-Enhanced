# usage (WSL, a few seconds): bash tests/disc_window_test.sh [OUT_DIR]   pictures disc_*.png there
T="$(cd "$(dirname "$0")" && pwd)"; O=${1:-$(mktemp -d)}; mkdir -p $O; S=$HOME/vs/pc/rood-boi/pc/third_party/SDL3/include; L=$(ls -t $HOME/.cache/rood-boi/third-party/sdl3-linux64-*/libSDL3.a | head -1)
gcc -std=gnu2x -O1 -g -Wall -Wextra -I$S $T/disc_window_test.c $L -lm -lpthread -ldl -o $O/t || exit 1
cd $O && SDL_VIDEO_DRIVER=dummy timeout 60 stdbuf -oL ./t; r=$?; python3 -c "
from PIL import Image; import glob
for f in glob.glob('*.bmp'): Image.open(f).save('disc_'+f[:-3]+'png')"; rm -f *.bmp t; exit $r
