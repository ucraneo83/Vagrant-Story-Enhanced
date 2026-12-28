"""Puts together a folder to play from. usage (WSL): package.py windows|deck FOLDER
An existing folder is updated: saves, settings, bindings, plugins of the player and the disc are kept. The folder never gets the disc from here.
Not for sharing: the program contains text built from the disc (doc 26)."""
import sys, os, shutil, pathlib, subprocess, json
kind, D = sys.argv[1], pathlib.Path(sys.argv[2]); R = pathlib.Path.home() / 'vs/pc/rood-boi'; win = kind == 'windows'; assert kind in ('windows', 'deck')
exe = R / ('pc/build/win64/rood.exe' if win else 'pc/build/boot64/rood_battle_probe'); out = D / ('rood.exe' if win else 'rood'); D.mkdir(parents=True, exist_ok=True)
new = out.with_name(out.name + '.new'); subprocess.run([str(pathlib.Path.home() / 'vs/pc/sysroot/usr/bin/x86_64-w64-mingw32-strip') if win else 'strip', '--strip-debug', '-o', str(new), str(exe)], check=True)
if out.exists():
    old = D / 'pc/build/old'; old.mkdir(parents=True, exist_ok=True)
    for f in old.iterdir():
        try: f.unlink()
        except OSError: pass
    out.replace(old / f'{out.name}.{os.getpid()}')          # a program still in use can be moved, not replaced
new.replace(out); out.chmod(0o755)
# the 44,000 files of pc/assets are ours never: copied only when the pinned base changes (slow across the WSL border)
base = subprocess.run(['git', '-C', str(R), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip(); stamp = D / 'pc/build/assets.txt'
for tree in ('lighting', 'pc/assets', 'pc/third_party/fonts', 'pc/plugins'):
    if tree in ('lighting', 'pc/assets') and stamp.exists() and stamp.read_text() == base: continue
    shutil.copytree(R / tree, D / tree, dirs_exist_ok=True, copy_function=shutil.copy, ignore=shutil.ignore_patterns('__pycache__'))
stamp.parent.mkdir(parents=True, exist_ok=True); stamp.write_text(base)
# the few of them pc/apply.py changes: always
for f in subprocess.run(['git', '-C', str(R), 'diff', '--name-only', 'HEAD', '--', 'pc/assets', 'lighting'], capture_output=True, text=True, check=True).stdout.split('\n'):
    if f and (R / f).exists(): (D / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(R / f, D / f)
lic = D / 'licenses'; lic.mkdir(exist_ok=True)
for name, src in (('LICENSE.txt', 'LICENSE'), ('THIRD_PARTY.md', 'THIRD_PARTY.md'), *((n + '.txt', f'pc/third_party/{p}') for n, p in (('SDL3', 'SDL3/LICENSE.txt'), ('imgui', 'imgui/LICENSE.txt'), ('ImGuizmo', 'ImGuizmo/LICENSE'), ('lua', 'lua/LICENSE'), ('msdfgen', 'msdfgen/LICENSE.txt'), ('smaa', 'smaa/LICENSE.txt'), ('glslang', 'glslang/LICENSE.txt'), ('psycross', 'psycross/LICENSE'), ('psycross-audio', 'psycross-audio/LICENSE')))): shutil.copy2(R / src, lic / name)
for f in (pathlib.Path(__file__).resolve().parents[2] / 'pc/licenses').glob('*.txt'): shutil.copy(f, lic / f.name)
for e in ('disks', 'pc/user', 'pc/save', 'pc/lights', 'pc/build/boot'): (D / e).mkdir(parents=True, exist_ok=True)
# ---- first start: the remastered look (Options > Look); later starts keep what the player chose
quality = 'balanced' if win else 'handheld'; first = D / 'pc/first'; shutil.rmtree(first, ignore_errors=True); data = first / 'plugin_data/enhanced.look'; data.mkdir(parents=True)
# (pc/first: play.sh and play.bat copy it to pc/user when there are no settings yet, so an update never carries settings; written by the game itself, tests/pc_look.py)
(first / 'settings.cfg').write_text((pathlib.Path(__file__).resolve().parents[2] / f'pc/defaults/{quality}.cfg').read_text() + ('window_mode borderless\n' if win else 'window_mode borderless\nui_scale 100\nui_text_min 2.2\n'))
(data / 'settings.json').write_text(json.dumps({'look': 'remastered', 'quality': quality}, indent=2) + '\n')
if win:
    (D / 'play.bat').write_bytes(b'\r\n'.join(x.encode() for x in ('@echo off', 'rem Vagrant Story Enhanced for Windows. The log goes to rood.log. F1 or Escape opens the editor.', 'cd /d "%~dp0"',
        'if not exist disks\\SLUS-01040.bin (', '    echo Put your own disc image here first: disks\\SLUS-01040.bin', '    pause', '    exit /b 1', ')',
        'if not defined ROOD_RENDERER set ROOD_RENDERER=vulkan', 'if not defined ROOD_SETTINGS set ROOD_SETTINGS=pc/user/settings.cfg', 'if not exist pc\\build\\boot mkdir pc\\build\\boot', 'if not exist pc\\user\\settings.cfg xcopy /e /i /q /y pc\\first pc\\user > nul', 'if not exist pc\\user\\.textures_12 (findstr /c:"remastered" pc\\user\\plugin_data\\enhanced.look\\settings.json > nul 2> nul && (echo smooth_textures 2)>> pc\\user\\settings.cfg)', 'if not exist pc\\user\\.textures_12 type nul > pc\\user\\.textures_12', 'if not exist pc\\user\\.glows_13 (echo enh_soft_light 0)>> pc\\user\\settings.cfg', 'if not exist pc\\user\\.glows_13 type nul > pc\\user\\.glows_13', '.\\rood.exe --window %* 2> rood.log',
        'if errorlevel 1 (', '    echo The game stopped with an error; the end of rood.log:', '    powershell -NoProfile -Command "Get-Content rood.log -Tail 25"', '    pause', ')', '')))
else:
    libs = D / 'lib'; libs.mkdir(exist_ok=True)
    for l in ('libstdc++.so.6', 'libgcc_s.so.1'): shutil.copy2(subprocess.run(['gcc', '-print-file-name=' + l], capture_output=True, text=True).stdout.strip(), libs / l)
    sh = D / 'play.sh'; sh.write_text('''#!/usr/bin/env bash
# Vagrant Story Enhanced for Linux and Steam Deck. The log goes to rood.log.
cd "$(dirname "$(readlink -f "$0")")" || exit 1
if [ ! -f disks/SLUS-01040.bin ]; then
    text="Put your own disc image here first: $PWD/disks/SLUS-01040.bin"
    echo "$text"; command -v kdialog > /dev/null && kdialog --sorry "$text"; exit 1
fi
mkdir -p pc/build/boot pc/user
[ -f pc/user/settings.cfg ] || cp -r pc/first/. pc/user/
# settings of the first Steam Deck version: its menus did not fit the screen's height, its full screen did not always fill the screen
sed -i -e 's/^window_mode fullscreen$/window_mode borderless/' pc/user/settings.cfg
# menu size: the ones set up before build 5 were too large for some pages; once, so another choice in the menu stays
[ -f pc/user/.menu_size_5 ] || { sed -i -E 's/^ui_scale (133|111)$/ui_scale 100/' pc/user/settings.cfg; touch pc/user/.menu_size_5; }
# build 6 made the Handheld quality lighter: once for settings from before, when the remastered look is on
[ -f pc/user/.light_6 ] || { L=pc/user/plugin_data/enhanced.look/settings.json; grep -qs '"handheld"' $L && grep -qs '"remastered"' $L && ! grep -q '^enh_small_light ' pc/user/settings.cfg && echo 'enh_small_light 1' >> pc/user/settings.cfg; touch pc/user/.light_6; }
# build 12: fine textures, once, when the remastered look is on (Graphics > Textures changes them)
[ -f pc/user/.textures_12 ] || { L=pc/user/plugin_data/enhanced.look/settings.json; if grep -qs '"remastered"' $L; then sed -i '/^smooth_textures /d' pc/user/settings.cfg; grep -qs '"low"' $L && echo 'smooth_textures 1' >> pc/user/settings.cfg || echo 'smooth_textures 2' >> pc/user/settings.cfg; fi; touch pc/user/.textures_12; }
# build 13: spells and glows as bright as on the PlayStation, once (Enhanced help > Soft light effects changes it)
[ -f pc/user/.glows_13 ] || { sed -i 's/^enh_soft_light .*/enh_soft_light 0/' pc/user/settings.cfg; touch pc/user/.glows_13; }
export ROOD_RENDERER="${ROOD_RENDERER:-vulkan}" ROOD_SETTINGS="${ROOD_SETTINGS:-pc/user/settings.cfg}"
# the window has the screen's size from the start (Gaming Mode does not always enlarge it later), unless a window was chosen in the menu
grep -qs "^window_mode windowed" "$ROOD_SETTINGS" || export ROOD_WINDOW_DESKTOP=1
# only when the system's own C++ library is too old for the program
if ! ldd ./rood > /dev/null 2>&1 || ldd ./rood 2>&1 | grep -q "not found"; then export LD_LIBRARY_PATH="$PWD/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"; fi
exec ./rood --window "$@" 2> rood.log
'''); sh.chmod(0o755)
(D / 'README.txt').write_bytes((pathlib.Path(__file__).resolve().parents[2] / 'pc/README_PLAY.txt').read_text(encoding='utf-8').replace('\n', '\r\n' if win else '\n').encode())
print(f'{D}: {kind} folder ready, program {out.stat().st_size >> 20} MB, disc {"there" if (D / "disks/SLUS-01040.bin").exists() else "missing: disks/SLUS-01040.bin"}')
