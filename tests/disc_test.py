"""Finding the disc (pc/enh_disc.c): as it is, under another name, in a zip, in numbered parts, damaged, missing, stopped. Built alone, with a small stand-in for the disc; `real ZIP...` tries the owner's own files as well.
usage (WSL, a few seconds): python3 -I tests/disc_test.py [real FILE...]"""
import sys, os, pathlib, subprocess, tempfile, zipfile, zlib, random, shutil, time
R = pathlib.Path(__file__).resolve().parents[1]; W = pathlib.Path(tempfile.mkdtemp(dir=pathlib.Path.home())); X = W / 'finder'; bad = 0
subprocess.run(['gcc', '-O2', '-Wall', '-Wextra', '-Werror', '-fsanitize=address,undefined', '-DENH_DISC_TEST', str(R / 'pc/enh_disc.c'), '-o', str(X)], check=True)
random.seed(4); disc = b''.join(random.choice((bytes(3000), random.randbytes(2352), b'VAGRANT STORY ' * 170)) for _ in range(14000)); crc = zlib.crc32(disc); other = disc[:-1] + b'?'
def case(name, files, want, says='', keep=(), env={}, name_of=None):
    """files: {path: bytes, or {name in the zip: (bytes, method)}}; want: READY or NONE; says: words of the log; keep: files that must be the disc afterwards"""
    global bad; D = W / 'folder'; shutil.rmtree(D, ignore_errors=True); (D / 'disks').mkdir(parents=True); (D / 'pc/user').mkdir(parents=True)
    for p, v in files.items():
        (D / p).parent.mkdir(parents=True, exist_ok=True)
        if isinstance(v, bytes): (D / p).write_bytes(v); continue
        with zipfile.ZipFile(D / p, 'w') as z:
            for n, (b, m) in v.items(): z.writestr(n, b, m)
    before = {p: (D / p).read_bytes() for p in files}; runs = []
    for _ in range(2):
        r = subprocess.run([X, str(len(disc)), f'{crc:X}'], cwd=D, capture_output=True, text=True, env={**os.environ, **env}); runs.append(r.stdout + r.stderr)
    t = runs[0]; ok = want in t.split() and says in t and all((D / k).read_bytes() == disc for k in keep) and all((D / p).read_bytes() == b for p, b in before.items()) and not list(D.rglob('*.part'))
    if want == 'NONE': ok = ok and not (D / 'disks/SLUS-01040.bin').exists()
    if want == 'READY': ok = ok and 'READY' in runs[1] and 'unpacking' not in runs[1] and 'joining' not in runs[1]
    if name_of: ok = ok and f'ROOD_DISC={name_of}' in t and f'ROOD_DISC={name_of}' in runs[1]
    bad += not ok; print('ok   ' if ok else 'WRONG', name, '' if ok else '\n' + t)
S, Z = zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED; B = 'disks/SLUS-01040.bin'; third = len(disc) // 3; P = [disc[:third], disc[third:2 * third + 7], disc[2 * third + 7:]]
case('as it is', {B: disc}, 'READY', keep=[B]); case('nothing there', {}, 'NONE', 'Your own disc is needed')
case('another name', {'disks/my game.BIN': disc}, 'READY', name_of='disks/my game.BIN'); case('another name, beside the program', {'vs.img': disc}, 'READY', name_of='./vs.img')
case('zip', {'disks/anything.zip': {'readme.txt': (b'x', Z), 'Vagrant Story (USA)/Vagrant Story (USA).bin': (disc, Z), 'a.cue': (b'c', Z)}}, 'READY', 'unpacking', [B]); case('zip, not packed', {'disks/a.ZIP': {'x.bin': (disc, S)}}, 'READY', 'unpacking', [B])
case('zip beside the program', {'a.zip': {'x.bin': (disc, Z)}}, 'READY', 'unpacking', [B]); case('two zips, the right one by checksum', {'disks/a.zip': {'x.bin': (other, Z)}, 'disks/b.zip': {'x.bin': (disc, Z)}}, 'READY', 'unpacking disks/b.zip', [B])
case('four-part style: a part in each zip', {f'disks/p{i + 1}.zip': {f'SLUS-01040.bin.00{i + 1}': (P[i], Z)} for i in range(3)}, 'READY', 'joining 3 parts', [B]); case('loose parts', {f'disks/d.bin.00{i + 1}': P[i] for i in range(3)}, 'READY', 'joining 3 parts', [B])
case('parts loose and zipped', {**{f'disks/d.bin.00{i + 1}': P[i] for i in range(3)}, **{f'disks/p{i + 1}.zip': {f'd.bin.00{i + 1}': (P[i], Z)} for i in range(3)}}, 'READY', 'joining 3 parts', [B])
case('a part missing', {f'disks/p{i + 1}.zip': {f'd.bin.00{i + 1}': (P[i], Z)} for i in (0, 2)}, 'NONE', 'parts of the disc are missing'); case('wrong disc in a zip', {'disks/a.zip': {'x.bin': (other, Z)}}, 'NONE', 'not this game'); case('wrong disc as it is', {'disks/x.bin': other}, 'NONE', 'not this game')
case('another size', {'disks/x.bin': disc[:-2352]}, 'NONE', 'This file is another one: x.bin'); case('player stops it', {'disks/a.zip': {'x.bin': (disc, Z)}}, 'NONE', env={'STOP_AT': '0.3'}); case('unknown packing', {'disks/a.zip': {'x.bin': (disc, zipfile.ZIP_LZMA)}}, 'NONE', 'ordinary zip'); case('empty zip and other files', {'disks/a.zip': {}, 'disks/b.zip': b'PK', 'disks/c.zip': b'', 'README.txt': b'hello'}, 'NONE', 'Your own disc is needed')
q = {'x.bin': (disc, Z)}; case('make one', {'disks/a.zip': q}, 'READY', 'unpacking', [B]); z = bytearray((W / 'folder/disks/a.zip').read_bytes()); z[len(z) // 2] ^= 255; case('damaged zip', {'disks/a.zip': bytes(z)}, 'NONE'); case('cut-off zip', {'disks/a.zip': bytes(z[:len(z) // 2])}, 'NONE')
def again(name, want, says=''):
    global bad; r = subprocess.run([X, str(len(disc)), f'{crc:X}'], cwd=W / 'folder', capture_output=True, text=True); ok = want in r.stdout.split() and says in r.stdout + r.stderr; bad += not ok; print('ok   ' if ok else 'WRONG', name, '' if ok else r.stdout + r.stderr)
case('a chosen file in another folder', {'other/my game.bin': disc}, 'READY', env={'CHOSEN': 'other/my game.bin'}, name_of='other/my game.bin'); again('  and at the next start, without choosing', 'READY', 'ROOD_DISC=other/my game.bin')
case('a chosen zip in another folder', {'other/a.zip': {'x.bin': (disc, Z)}}, 'READY', 'unpacking', [B], env={'CHOSEN': 'other/a.zip'}); again('  and at the next start', 'READY')
case('one of the parts chosen', {f'other/p{i + 1}.zip': {f'SLUS-01040.bin.00{i + 1}': (P[i], Z)} for i in range(3)}, 'READY', 'joining 3 parts', [B], env={'CHOSEN': 'other/p2.zip'}); case('a wrong file chosen', {'other/x.bin': other}, 'NONE', 'not this game', env={'CHOSEN': 'other/x.bin'})
if sys.argv[1:2] == ['real']:
    D = W / 'real'; (D / 'disks').mkdir(parents=True); [os.symlink(pathlib.Path(f).resolve(), D / 'disks' / pathlib.Path(f).name) for f in sys.argv[2:]]; t = time.time(); r = subprocess.run([X, '750643152', 'EB695A2E'], cwd=D, capture_output=True, text=True); ok = 'READY' in r.stdout; bad += not ok; print('ok   ' if ok else 'WRONG', 'the owner\'s files', f'{time.time() - t:.1f}s', r.stdout, r.stderr)
shutil.rmtree(W); print('all as expected' if not bad else f'WRONG: {bad}'); sys.exit(bool(bad))
