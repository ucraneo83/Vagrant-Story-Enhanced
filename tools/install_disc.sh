# usage: install_disc.sh VERSION   puts the patched disc under a fixed name, so emulator saves keep working between versions
set -e
P=${VSE:-$HOME/VagrantStoryEnhanced}; D="$P/game/Vagrant Story Enhanced"; N="Vagrant Story Enhanced"; V=$1
mkdir -p "$D"; ~/vs/rood-reverse/tools/xdelta/xdelta3 -d -f -s "$P/game/Vagrant Story (USA).bin" "$P/releases/vs-enhanced-$V.xdelta" "$D/new.tmp"
mv -f "$D/new.tmp" "$D/$N.bin"
printf 'FILE "%s.bin" BINARY\r\n  TRACK 01 MODE2/2352\r\n    INDEX 01 00:00:00\r\n' "$N" > "$D/$N.cue"
echo "$V" > "$D/version.txt"; sha1sum "$D/$N.bin"; ls -la "$D"
