# Makes both archives from the finished builds, without disc, saves and settings, and checks the Deck folder first. usage (WSL): release.sh
set -e; P=${VSE:-$HOME/VagrantStoryEnhanced}; cd $P; T=$HOME/vs/pc/decktest; D=$HOME/vs/pc/deck; N=$(grep -A1 '^BUILDS' pc/README_PLAY.txt | sed -nE '2s/^ *([0-9]+) .*/\1/p')
python3 -I tools/pc/package.py deck $D | tail -1; cp $D/{rood,play.sh,README.txt,TESTING.md} $T/; rm -rf $T/lib; rm -f $T/rood_* game/PC/rood_*.exe; cp -r $D/pc/{plugins,first,assets,third_party} $T/pc/; cp -r $D/licenses $T/; cmp $D/pc/third_party/fonts/AsapCondensed/AsapCondensed-Bold-Wide.ttf $T/pc/third_party/fonts/AsapCondensed/AsapCondensed-Bold-Wide.ttf
bash tools/pc/check_glibc.sh $T/rood
timeout 150 python3 tests/pc_deckquick.py $T game/PC-tests/keep/card.mcd 48031 null
pack() { # SOURCE ARCHIVE PROGRAM
mkdir -p ~/vs/tmp; export TMPDIR=~/vs/tmp # (/tmp is held in memory)
  W=$(mktemp -d); G=$W/VagrantStoryEnhanced; mkdir $G; (cd "$1"; tar cf - --exclude=./disks --exclude=./pc/save --exclude=./pc/user --exclude=./pc/build --exclude=./pc/tools --exclude=./speedtest_result.txt --exclude='*.log' --exclude=__pycache__ .) | tar xf - -C $G
  (cd $G; mkdir -p disks pc/save pc/user pc/build); [ $(find $W -type f | grep -ciE 'SLUS-01040|\.bin$|\.mcd$') = 0 ] || { echo "PRIVATE FILES INSIDE"; exit 1; }; [ $(find $W -type f -size +20M | wc -l) = 1 ] || { echo "MORE THAN ONE PROGRAM INSIDE"; exit 1; }
  odd=$(ls $G | grep -vxE 'README.txt|TESTING.md|disks|licenses|lighting|pc|play.sh|play.bat|rood|rood.exe' || true); [ -z "$odd" ] || { echo "NOT PART OF THE GAME: $odd"; exit 1; }   # build 15 for Windows carried speedtest_result.txt
  if grep -rlI "$USER" $G; then echo "THE USER'S NAME IS IN THESE FILES"; exit 1; fi
  grep -qaE "BUILD $N($|[^0-9])" $G/$3 && grep -A1 '^BUILDS' $G/README.txt | grep -q "^  $N (" || { echo "PROGRAM OR GUIDE IS NOT BUILD $N"; exit 1; }
  c=$(python3 -c 'import sys, zlib; print("%08X" % zlib.crc32(open(sys.argv[1], "rb").read()))' $G/$3); grep -q "^ *CRC32 of the program:.*($3) $c" $G/README.txt || { echo "THE GUIDE DOES NOT NAME THIS PROGRAM: $3 $c"; exit 1; }
  rm -f "$2"; tar czf "$2" --owner=0 --group=0 --numeric-owner -C $W VagrantStoryEnhanced; rm -rf $W; ls -la "$2"; }
for d in $D $T game/PC; do sed "s/\$/$([ $d = game/PC ] && printf '\\r')/" pc/README_PLAY.txt > $d/README.txt; cp pc/TESTING.md $d/; done
pack $T game/VagrantStoryEnhanced-SteamDeck.tar.gz rood & a=$!; pack game/PC game/VagrantStoryEnhanced-Windows.tar.gz rood.exe & b=$!; wait $a; wait $b
