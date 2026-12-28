# Makes both archives from the finished builds, without disc, saves and settings, and checks the Deck folder first. usage (WSL): release.sh
set -e; P=${VSE:-$HOME/VagrantStoryEnhanced}; cd $P; T=$HOME/vs/pc/decktest; D=$HOME/vs/pc/deck
python3 -I tools/pc/package.py deck $D | tail -1; cp $D/{rood,play.sh,README.txt} $T/; rm -f $T/rood_* game/PC/rood_*.exe; cp -r $D/pc/{plugins,first,assets,third_party} $T/pc/; cp -r $D/licenses $T/; cmp $D/pc/third_party/fonts/AsapCondensed/AsapCondensed-Bold-Wide.ttf $T/pc/third_party/fonts/AsapCondensed/AsapCondensed-Bold-Wide.ttf
timeout 150 python3 tests/pc_deckquick.py $T game/PC-tests/keep/card.mcd 48031 null
pack() { # SOURCE ARCHIVE
  W=$(mktemp -d); mkdir $W/VagrantStoryEnhanced; (cd "$1"; tar cf - --exclude=./disks --exclude=./pc/save --exclude=./pc/user --exclude=./pc/build --exclude=./pc/tools --exclude='*.log' --exclude=__pycache__ .) | tar xf - -C $W/VagrantStoryEnhanced
  (cd $W/VagrantStoryEnhanced; mkdir -p disks pc/save pc/user pc/build); [ $(find $W -type f | grep -ciE 'SLUS-01040|\.bin$|\.mcd$') = 0 ] || { echo "PRIVATE FILES INSIDE"; exit 1; }; [ $(find $W -type f -size +20M | wc -l) = 1 ] || { echo "MORE THAN ONE PROGRAM INSIDE"; exit 1; }; tar czf "$2" -C $W VagrantStoryEnhanced; rm -rf $W; ls -la "$2"; }
cp pc/README_PLAY.txt game/PC/README.txt; pack $T game/VagrantStoryEnhanced-SteamDeck.tar.gz & pack game/PC game/VagrantStoryEnhanced-Windows.tar.gz & wait
