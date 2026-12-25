"""Runs a program on its own hidden Windows desktop: no window on the user's screen, no focus taken, real graphics card.
python tools/hidden.py <seconds> <exe> [args...]   One run at a time (others wait their turn). Refuses while League (its client counts too) or any full-screen program is open, so it never costs the user frames."""
import ctypes as C, ctypes.wintypes as W, subprocess, sys, os, time
k, u = C.WinDLL("kernel32", use_last_error=True), C.WinDLL("user32", use_last_error=True)
class SI(C.Structure): _fields_ = [("cb", W.DWORD), ("r", W.LPWSTR), ("desk", W.LPWSTR), ("title", W.LPWSTR)] + [(n, W.DWORD) for n in "x y w h cx cy fill flags".split()] + [("show", W.WORD), ("cb2", W.WORD), ("r2", C.c_void_p), ("i", W.HANDLE), ("o", W.HANDLE), ("e", W.HANDLE)]
class PI(C.Structure): _fields_ = [("p", W.HANDLE), ("t", W.HANDLE), ("pid", W.DWORD), ("tid", W.DWORD)]
class SA(C.Structure): _fields_ = [("n", W.DWORD), ("d", C.c_void_p), ("inh", W.BOOL)]
u.CreateDesktopW.restype = W.HANDLE; u.CreateDesktopW.argtypes = [W.LPCWSTR, C.c_void_p, C.c_void_p, W.DWORD, W.DWORD, C.c_void_p]
k.CreateFileW.restype = W.HANDLE; k.CreateFileW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, C.c_void_p, W.DWORD, W.DWORD, W.HANDLE]
k.WaitForSingleObject.argtypes = [W.HANDLE, W.DWORD]; k.TerminateProcess.argtypes = [W.HANDLE, W.UINT]; k.GetExitCodeProcess.argtypes = [W.HANDLE, C.c_void_p]; k.CloseHandle.argtypes = [W.HANDLE]; u.CloseDesktop.argtypes = [W.HANDLE]          # without these a handle beyond 32 bits is "too long to convert"
def busy():
    if any(x in subprocess.run(["tasklist"], capture_output=True, text=True).stdout for x in ("League of Legends.exe", "LeagueClient.exe")): return "League is open (the owner is playing or between two matches)"
    q = C.c_int(); C.WinDLL("shell32").SHQueryUserNotificationState(C.byref(q)); return "the user has a full-screen program open" if q.value in (2, 3) and os.environ.get("OWNER_AWAY") != "1" else ""          # OWNER_AWAY=1 only when the owner has said that the card is free (23 Dec: "in bed for the night use the gpu as needed"); League still counts
def turn(wait=540):
    """one picture run at a time on this machine"""
    k.CreateMutexW.restype = W.HANDLE; m = k.CreateMutexW(None, False, "hexdefense_hidden_gpu"); r = k.WaitForSingleObject(m, int(wait * 1000))
    if r not in (0, 0x80): print("another picture run did not finish in time"); sys.exit(4)
    return m
def run(secs, cmd, log):
    name = "hexhidden%d" % os.getpid(); d = u.CreateDesktopW(name, None, None, 0, 0x10000000, None)
    if not d: raise C.WinError(C.get_last_error())
    sa = SA(C.sizeof(SA), None, True); f = k.CreateFileW(log, 0x40000000, 3, C.byref(sa), 2, 0x80, None)
    s = SI(); s.cb = C.sizeof(SI); s.desk = "WinSta0\\" + name; s.flags = 0x100; s.o = s.e = f; p = PI()
    if not k.CreateProcessW(None, C.create_unicode_buffer(subprocess.list2cmdline(cmd)), None, None, True, 0x08000000 | 0x4000, None, None, C.byref(s), C.byref(p)): raise C.WinError(C.get_last_error())
    done = k.WaitForSingleObject(p.p, int(secs * 1000)) == 0
    if not done: k.TerminateProcess(p.p, 1); print("stopped after", secs, "s")
    code = W.DWORD(); k.GetExitCodeProcess(p.p, C.byref(code)); k.CloseHandle(f); u.CloseDesktop(W.HANDLE(d)); return code.value
if __name__ == "__main__":
    turn(); why = busy()
    if why: print("NOT RUN:", why); sys.exit(3)
    log = os.path.abspath("out/hidden_%d.log" % os.getpid()); c = run(float(sys.argv[1]), sys.argv[2:], log); print(open(log, errors="replace").read()); os.remove(log); print("exit", hex(c)); sys.exit(1 if c else 0)
