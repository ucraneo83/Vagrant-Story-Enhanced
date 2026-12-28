# source this in WSL before building the PC version (nothing here is installed system-wide)
PC=$HOME/vs/pc
export PATH="$PC/wrap:$PC/sysroot/usr/bin:$PATH"   # wrap/: gives GCC 13 the C23 name it knows (-std=gnu23 -> gnu2x)
export ROOD_ZIG="$PC/zig/zig-x86_64-linux-0.17.0/zig" ROOD_ZIG_CACHE="$PC/zig/cache"
export C_INCLUDE_PATH="$PC/sysroot/usr/include${C_INCLUDE_PATH:+:$C_INCLUDE_PATH}" CPLUS_INCLUDE_PATH="$PC/sysroot/usr/include${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
