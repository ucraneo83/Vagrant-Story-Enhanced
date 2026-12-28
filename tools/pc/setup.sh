# One-time setup of the PC version's build tools in WSL, without root. Downloads about 215 MB (rood-boi, Zig, Ubuntu packages): ask the owner first.
set -e; PC=$HOME/vs/pc; HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p $PC/debs $PC/zig $PC/sysroot $PC/wrap; cd $PC
[ -d rood-boi ] || { git clone https://github.com/noprompt/rood-boi.git; git -C rood-boi checkout 22e901e9ea0d5390044b550b2f9d8270122df75d; }
Z=zig-x86_64-linux-0.17.0; [ -d zig/$Z ] || { (cd zig; curl -sSLO https://ziglang.org/download/0.17.0/$Z.tar.xz; echo "1cbe9df9f27e6b78d14ccbca43b6703a404ef79ef1c463de901d7f088d4e2026  $Z.tar.xz" | sha256sum -c -; tar xf $Z.tar.xz); }
cd debs; for p in $(apt-cache depends --recurse --no-recommends --no-suggests --no-conflicts --no-breaks --no-replaces --no-enhances gcc-mingw-w64-x86-64-posix g++-mingw-w64-x86-64-posix ninja-build libvulkan-dev gdb | grep "^[a-z]" | sort -u); do
  dpkg -s $p > /dev/null 2>&1 || apt-get download $p; done; for d in *.deb; do dpkg -x $d ../sysroot; done; cd ..
AS=$PC/sysroot/usr/bin/x86_64-w64-mingw32-as; head -c2 $AS | grep -q '#!' || mv $AS $AS.real; cp "$HERE/as_wrapper.py" $AS; chmod +x $AS     # works round an assembler bug, see the file
cat > wrap/x86_64-w64-mingw32-gcc-posix <<X
#!/bin/bash
# Ubuntu MinGW is GCC 13, which knows C23 only by its draft name
a=("\${@/#-std=gnu23/-std=gnu2x}"); exec $PC/sysroot/usr/bin/x86_64-w64-mingw32-gcc-posix "\${a[@]}"
X
cat > wrap/gdb <<X
#!/bin/bash
export LD_LIBRARY_PATH="$PC/sysroot/usr/lib/x86_64-linux-gnu:$PC/sysroot/lib/x86_64-linux-gnu\${LD_LIBRARY_PATH:+:\$LD_LIBRARY_PATH}"
exec $PC/sysroot/usr/bin/gdb --data-directory=$PC/sysroot/usr/share/gdb "\$@"
X
chmod +x wrap/*; echo "ready: source tools/pc_env.sh, link the ORIGINAL disc to rood-boi/disks/SLUS-01040.bin, then: python3 pc/tools/build_boot.py --target windows --nrd off"
