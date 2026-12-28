#!/usr/bin/python3
"""GNU as 2.45.90 (Ubuntu MinGW) adds a weak symbol position twice when it is used in the file that defines it. Weak names defined in the same
file are therefore made normal ones. Everything else goes through unchanged."""
import os, re, subprocess, sys, tempfile
real = os.path.realpath(__file__) + ".real"; args = sys.argv[1:]
src = [i for i, a in enumerate(args) if a.endswith((".s", ".S")) and os.path.isfile(a)]
pipe = not src and (not args or args[-1] == "-" or "-" in args)
if not src and not pipe: os.execv(real, [real] + args)
text = open(args[src[0]], "rb").read() if src else sys.stdin.buffer.read()
weak = set(re.findall(rb"^\s*\.weak\s+(\S+)", text, re.M))
if weak:
    defined = {w for w in weak if re.search(rb"^" + re.escape(w) + rb":", text, re.M)}
    if defined:
        text = re.sub(rb"^(\s*)\.weak(\s+)(\S+)", lambda m: m[1] + (b".globl" if m[3] in defined else b".weak") + m[2] + m[3], text, flags=re.M)
if src:
    with tempfile.NamedTemporaryFile(suffix=".s", delete=False) as f: f.write(text)
    args[src[0]] = f.name; r = subprocess.run([real] + args).returncode; os.unlink(f.name); sys.exit(r)
sys.exit(subprocess.run([real] + args, input=text).returncode)
