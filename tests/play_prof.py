"""Where the game spends its time from a save state (Linux): samples the program counter and the return addresses on the stack. usage: play_prof.py SNAPSHOT 'code run in a second thread, with s'  [SECONDS]"""
import sys, time, threading, ctypes, struct, bisect, collections, os; import play_lib as L
libc = ctypes.CDLL('libc.so.6', use_errno=True); libc.ptrace.argtypes = [ctypes.c_long, ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p]; libc.ptrace.restype = ctypes.c_long
SYM = sorted((int(l.split()[0], 16), l.split()[2]) for l in open(L.P.NM) if len(l.split()) == 3 and l.split()[1] in 'tTwW'); A = [a for a, _ in SYM]; TOP = A[-1] + 65536
def name(a): i = bisect.bisect_right(A, a) - 1; return SYM[i][1][:70] if i >= 0 and a < TOP and a - A[i] < 60000 else None
s = L.Play('prof', port=47733, snapshot=sys.argv[1]); pid = s.g.processes[0].pid; done = []; secs = float(sys.argv[3]) if len(sys.argv) > 3 else 25
print('map', open(f'/proc/{pid}/maps').readline().strip()[:80])
def work():
    try: exec(sys.argv[2])
    except BaseException as x: print('work', type(x).__name__, x)
    done.append(1)
self_, incl, n = collections.Counter(), collections.Counter(), 0; v0 = s.g.status()['vsync']; t0 = time.time(); th = threading.Thread(target=work, daemon=True); th.start(); mem = open(f'/proc/{pid}/mem', 'rb', 0)
class R(ctypes.Structure): _fields_ = [(k, ctypes.c_ulonglong) for k in 'r15 r14 r13 r12 rbp rbx r11 r10 r9 r8 rax rcx rdx rsi rdi orig_rax rip cs eflags rsp ss fs_base gs_base ds es fs gs'.split()]
def busiest():
    d = lambda: {t: sum(map(int, open(f'/proc/{pid}/task/{t}/stat').read().rsplit(')', 1)[1].split()[11:13])) for t in os.listdir(f'/proc/{pid}/task')}
    a = d(); time.sleep(1.5); b = d(); r = sorted(((b[t] - a.get(t, 0), int(t), open(f'/proc/{pid}/task/{t}/comm').read().strip()) for t in b), reverse=True); print('threads by work', r[:5]); return r[0][1]
time.sleep(3); pid0 = pid; tid = busiest()
while not done and time.time() - t0 < secs:
    if libc.ptrace(16, tid, None, None): print('attach', ctypes.get_errno()); break
    os.waitpid(tid, 0x40000000); r = R(); libc.ptrace(12, tid, None, ctypes.byref(r))
    try: mem.seek(r.rsp); st = struct.unpack('<512Q', mem.read(4096))
    except Exception: st = ()
    libc.ptrace(17, tid, None, None); n += 1; f = name(r.rip); self_[f or 'library'] += 1
    for q in {name(x) for x in st if A[0] <= x < TOP} | {f}: incl[q] += 1
    time.sleep(.02)
t = time.time() - t0; print('samples', n, 'seconds', round(t, 1))
print('SELF'); [print(f'  {c / n:5.0%} {k}') for k, c in self_.most_common(14)]; print('ON THE STACK (roughly)'); [print(f'  {c / n:5.0%} {k}') for k, c in incl.most_common(45)]
for p in s.g.processes: p.kill()
