# source this in WSL before building: puts the unpacked (no-root) toolchain on PATH
SR=$HOME/vs/sysroot/usr
export PATH="$SR/bin:$PATH"
export LD_LIBRARY_PATH="$SR/lib/x86_64-linux-gnu:$SR/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
[ -e "$SR/bin/clang-format" ] || ln -s clang-format-21 "$SR/bin/clang-format"
