"""Runs a command so quietly that a game on this computer does not notice: lowest priority, 4 of the 12 threads, at most two such commands at a time while a League match runs, five on 8 threads else (the others wait).
python tools/quiet.py <seconds> <command> [args...]      e.g. python tools/quiet.py 300 bash tools/smoke.sh
With OWNER_AWAY=1 (nobody sits at this computer) or nobody has touched it for five minutes: seven at a time, on all threads."""
import ctypes as C, os, subprocess, sys, time
def idle():
    """Seconds since somebody last touched the mouse or the keys of this computer."""
    class Last(C.Structure): _fields_ = [("size", C.c_uint), ("time", C.c_uint)]
    l = Last(8, 0); C.windll.user32.GetLastInputInfo(C.byref(l)); return ((C.windll.kernel32.GetTickCount() - l.time) & 0xFFFFFFFF) / 1000
MATCH = "League of Legends.exe" in subprocess.run(["tasklist", "/NH", "/FI", "IMAGENAME eq League of Legends.exe"], capture_output=True, text=True).stdout          # a match is on: two turns on 4 threads
AWAY = os.environ.get("OWNER_AWAY") == "1" or not MATCH and idle() > 300
TURNS = 7 if AWAY else 2 if MATCH else 5
k = C.WinDLL("kernel32", use_last_error=True); k.CreateMutexW.restype = k.GetCurrentProcess.restype = C.c_void_p; k.WaitForMultipleObjects.restype = C.c_ulong
k.CreateMutexW.argtypes = [C.c_void_p, C.c_int, C.c_wchar_p]; k.WaitForMultipleObjects.argtypes = [C.c_ulong, C.c_void_p, C.c_int, C.c_ulong]; k.ReleaseMutex.argtypes = [C.c_void_p]
k.SetPriorityClass.argtypes = [C.c_void_p, C.c_ulong]; k.SetProcessAffinityMask.argtypes = [C.c_void_p, C.c_size_t]
def hush():
    me = k.GetCurrentProcess(); k.SetPriorityClass(me, 0x4000 if AWAY else 0x40)          # children inherit both
    if not AWAY: k.SetProcessAffinityMask(me, 0xF00 if MATCH else 0xFF0)
def turn(secs):
    """Waits for one of the turns and gives it back as a handle, None if none came. Each turn is a mutex: if whoever has it is stopped from outside, Windows hands it on."""
    all_ = (C.c_void_p * TURNS)(*[k.CreateMutexW(None, 0, "hexdefense_turn_%d" % i) for i in range(TURNS)]); got = k.WaitForMultipleObjects(TURNS, all_, 0, int(secs * 1000))
    return next((all_[got - x] for x in (0, 0x80) if x <= got < x + TURNS), None)          # 0x80 and more: the one before did not give it back
if __name__ == "__main__":
    hush(); t = time.time(); mine = turn(900)
    if mine is None: sys.exit("waited 15 minutes for a turn, gave up")
    if time.time() - t > 5: print("(waited %d s for a turn)" % (time.time() - t), flush=True)
    try: p = subprocess.Popen(sys.argv[2:]); p.wait(float(sys.argv[1])); code = p.returncode
    except subprocess.TimeoutExpired: subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True); print("stopped after", sys.argv[1], "s"); code = 124
    finally: k.ReleaseMutex(mine)
    sys.exit(code)
