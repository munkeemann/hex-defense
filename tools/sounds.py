"""Sounds made here from noise and sine waves (numpy; without it this file starts itself again with the Python inside Blender).
  python tools/sounds.py                 all of them -> game/assets/audio/*.wav, then the import. Every sound is held to a loudness of its own
  python tools/sounds.py --check         length, loudness, brightness, strongest tone of every file, and whether the ones of 24 Dec 2026 keep their promises
  python tools/sounds.py --old horn      the horn as it was before (any of: horn die dawn victory upgrade boom quake boulder chain orb hit, or all); --new horn: the new one again
  python tools/sounds.py --fight <file>  how loud each sound is in a real night beside the music and the others; the night comes from tools/soundtest.sh fight
  python tools/sounds.py --masks [name]  every sound the scripts play in a fight, as loud as they ask for it, against the night of every theme: does it come through in its own pitches?
  python tools/sounds.py --page          out/review/listen.html: old and new beside each other, and two loops that are not in the game"""
import sys, os, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "../game/assets/audio"); OLD = os.path.join(HERE, "../game/assets/audio_old"); ARG = sys.argv[1:]
GODOT = os.path.expanduser("~/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"); BLENDER = r"E:\Blender\blender-5.2.2-windows-x64\5.2\python\bin\python.exe"
def bring_in():
    """the engine reads the changed files"""
    subprocess.run([GODOT, "--headless", "--path", os.path.join(HERE, "../game"), "--import", "--", "--x"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600); print("imported: the game has it from its next start")
# ------------------------------------------------------------------ back to an old sound, and forward again (needs no numpy)
WAS = {"horn": "horn", "die1": "die", "die2": "die", "die3": "die", "wave_clear": "chest", "victory": "chest", "raise": "raise", "boom": "boom", "quake": "quake", "boulder": "boulder", "chain": "chain", "orb": "orb", "hit": "hit"}          # the new file and what was heard there before
CALLED = {"die": ["die1", "die2", "die3"], "dawn": ["wave_clear"], "upgrade": ["raise"], "lightning": ["chain"], "all": list(WAS)}
if "--old" in ARG or "--new" in ARG:
    back = "--old" in ARG; words = [a for a in ARG if not a.startswith("--")]; names = [n for w in words for n in CALLED.get(w, [w])]
    if not names or any(n not in WAS for n in names): sys.exit("which one? " + " ".join(sorted(set(WAS) - {"die1", "die2", "die3", "wave_clear", "raise"} | set(CALLED))))
    for n in names: shutil.copyfile(os.path.join(OLD, WAS[n] + ".wav") if back else os.path.join(OLD, "new", n + ".wav"), os.path.join(OUT, n + ".wav")); print(n, "is the old one again" if back else "is the new one again")
    bring_in(); sys.exit()
try: import numpy as np, wave
except ImportError:
    if not os.path.exists(BLENDER) or os.path.samefile(sys.executable, BLENDER): sys.exit("this needs numpy")
    sys.exit(subprocess.run([BLENDER, os.path.abspath(__file__), *ARG]).returncode)
R = 22050; rng = np.random.default_rng(7)
t = lambda s: np.arange(int(R * s)) / R
noise = lambda s: rng.standard_normal(int(R * s))
def band(x, lo, hi, soft=0.35):
    """keeps what lies between two pitches (Hz), with soft edges"""
    f = np.fft.rfftfreq(len(x), 1 / R) + 1e-6; g = 1 / (1 + (lo / f) ** (2 / soft)) / (1 + (f / hi) ** (2 / soft)); return np.fft.irfft(np.fft.rfft(x) * g, len(x))
def fade(n, rise, fall): a = t(n); return np.minimum(a / max(rise, 1e-4), 1) * np.exp(-np.maximum(a - rise, 0) / fall)
def sweep(n, a, b, k): x = t(n); return np.sin(2 * np.pi * np.cumsum(b + (a - b) * np.exp(-x / k)) / R)          # a tone that falls from a to b
def put(*parts):
    """[when, sound, how loud] laid over each other"""
    out = np.zeros(max(int(p[0] * R) + len(p[1]) for p in parts))
    for at, x, k in parts: i = int(at * R); out[i:i + len(x)] += x * k
    return out
def norm(x): return x / (abs(x).max() + 1e-9)
# ------------------------------------------------------------------ how loud, how bright, which tone
def read(path):
    w = wave.open(path); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768; r = w.getframerate(); w.close(); return x, r
def write(path, x, r=None):
    w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(r or R); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
db = lambda v: 20 * np.log10(max(v, 1e-9)); amp = lambda d: 10 ** (d / 20)
def ear(f):
    """the A curve: how much of each pitch the ear takes"""
    q = np.maximum(f, 1e-3) ** 2; return 12194 ** 2 * q ** 2 / ((q + 20.6 ** 2) * np.sqrt((q + 107.7 ** 2) * (q + 737.9 ** 2)) * (q + 12194 ** 2)) * 10 ** 0.1
small = lambda f: 1 / np.sqrt(1 + (250 / np.maximum(f, 1e-3)) ** 8)          # what the speakers of a Steam Deck give back of it: next to nothing under 250 Hz
def through(x, r, curve): n = len(x) + r // 10; return np.fft.irfft(np.fft.rfft(x, n) * curve(np.fft.rfftfreq(n, 1 / r)), n)
def loudest(x, r, secs=0.125):
    """the loudest eighth of a second"""
    k = int(r * secs); c = np.concatenate([[0], np.cumsum(x ** 2)]); return db(np.sqrt((c[k:] - c[:-k]).max() / k if len(x) > k else c[-1] / k))
def heard(x, r=R): return loudest(through(x, r, ear), r)
def heard_small(x, r=R): return loudest(through(x, r, lambda f: ear(f) * small(f)), r)
def share(x, r=R, over=250): p = abs(np.fft.rfft(x - x.mean())) ** 2; return p[np.fft.rfftfreq(len(x), 1 / r) > over].sum() / p.sum()
def tone(x, r=R): n = max(len(x), r); return np.fft.rfftfreq(n, 1 / r)[abs(np.fft.rfft((x - x.mean()) * np.hanning(len(x)), n)).argmax()]
HEAVY = ["raise", "boom", "quake", "boulder", "chain", "orb"]; DECK = ("die1", "die2", "die3")
def same(a, b): return os.path.exists(a) and os.path.exists(b) and open(a, "rb").read() == open(b, "rb").read()
def look(path):
    x, r = read(path); return {"len": len(x) / r, "peak": abs(x).max(), "rms": db(np.sqrt((x ** 2).mean())), "ear": heard(x, r), "small": heard_small(x, r), "share": 100 * share(x, r), "tone": tone(x, r), "dc": x.mean(), "ends": max(abs(x[0]), abs(x[-1]))}
def says(name, q): return f"{name:12s} {q['len']:5.2f} s  {q['peak']:5.2f}  {q['rms']:6.1f}  {q['ear']:6.1f}  {q['small']:6.1f}   {q['share']:4.0f}%  {q['tone']:6.0f} Hz  {q['dc']:+.4f}"
TITLE = f"{'':12s}  length   peak    loud  to ear  small   >250   strongest      DC          (loud: the whole file. To ear: its loudest eighth of a second, dB A. Small: the same from speakers that give nothing back under 250 Hz)"
def check():
    """every file, and what the new ones promise. One that was put back to the old sound is not judged"""
    out = [TITLE]; bad = []; now = {f[:-4]: look(os.path.join(OUT, f)) for f in sorted(os.listdir(OUT)) if f.endswith(".wav")}; out += [says(n, q) for n, q in now.items()]
    out += ["", "BEFORE (die, chest: what was heard at a death, at dawn and at a victory)"] + [says(f[:-4], look(os.path.join(OLD, f))) for f in sorted(os.listdir(OLD)) if f.endswith(".wav")] + ["", "AFTER, against what was heard there before"]
    for n, w in WAS.items():
        if n not in now: bad.append(f"{n} is not there"); continue
        q = now[n]; o = look(os.path.join(OLD, w + ".wav")); out.append(says(n, q) + f"   to ear {q['ear'] - o['ear']:+5.1f} dB, small speakers {q['small'] - o['small']:+5.1f} dB")
        if same(os.path.join(OUT, n + ".wav"), os.path.join(OLD, w + ".wav")): out[-1] += "   (the old one)"; continue
        rules = [(q["dc"] ** 2 < 1e-6, "its middle is not at zero"), (q["peak"] <= 0.95, "it cuts off"), (q["ends"] < 0.01, "it clicks at an end")]
        if n == "horn": rules += [(q["tone"] < 400, "its strongest tone is not under 400 Hz"), (abs(q["rms"] - o["rms"]) < 2, "it is not as loud as the old one")]
        if n in DECK: rules += [(q["tone"] < 600, "its strongest tone is not under 600 Hz"), (q["len"] <= 0.25, "it is longer than 0.25 s"), (q["ear"] <= o["ear"], "it is louder than the old one")]
        if n in HEAVY: rules += [(q["share"] >= 35, "less than 35% over 250 Hz"), (q["ear"] - o["ear"] <= 10, "more than 10 dB louder")]
        if n == "hit": rules += [(q["ear"] - o["ear"] <= 4, "more than 4 dB louder")]
        bad += [f"{n}: {why}" for good, why in rules if not good]
    out += [""] + ["FAIL " + b for b in bad] + [f"{len(WAS) - len({b.split(':')[0] for b in bad})} of {len(WAS)} new sounds keep their promises"]; print("\n".join(out))
    d = os.path.join(HERE, "../out/review"); os.makedirs(d, exist_ok=True); open(os.path.join(d, "sounds_before_after.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n"); return 1 if bad else 0
if "--check" in ARG: sys.exit(check())
NIGHT = -23.1 - 17.0; DAY = -20.5 - 17.0          # the two tracks as the game plays them at Music 3, dB A in the middle (measured with Blender's own reader of mp3 files)
def track(name, d=None):
    """a whole music track as numbers (one ear, 22050 a second): Blender itself reads mp3 and ogg"""
    d = d or os.path.join(HERE, "../out/review"); os.makedirs(d, exist_ok=True); f = next(os.path.join(OUT, name + e) for e in (".ogg", ".mp3") if os.path.exists(os.path.join(OUT, name + e))); p = os.path.join(d, name + "_all.npy")
    if not os.path.exists(p) or os.path.getmtime(p) < os.path.getmtime(f): exe = os.path.join(BLENDER.split("5.2\\python")[0], "blender.exe"); subprocess.run([exe, "-b", "--factory-startup", "--python-expr", f"import aud, numpy; x = aud.Sound.file({f!r}).data().mean(1); numpy.save({p!r}, x[: len(x) // 2 * 2].reshape(-1, 2).mean(1).astype('float32'))"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
    return np.load(p).astype(float)
def themes():
    """the night's track of every theme the player can pick: sfx.gd, THEMES"""
    import re; s = open(os.path.join(HERE, "../game/scripts/sfx.gd"), encoding="utf-8").read(); return {k: os.path.splitext(v)[0] for k, v in re.findall(r'"(\w+)": \["[^"]*", "[^"]*", "([^"]*)"\]', s[s.index("const THEMES"):].split("\n")[0])}
MUSIC = -17.0          # sfx.gd, LOUD, with the bus at Music 3
THIRDS = 50 * 2 ** (np.arange(24) / 3); W = 2048; HOP = 512          # the ear hears in bands of a third of an octave: a sound is covered by what lies in the same band, or a little under it
def bands(x):
    """how loud each band is, in dB, every 23 ms"""
    x = np.concatenate([np.zeros(W // 2), x, np.zeros(W)]); k = (len(x) - W) // HOP + 1; f = np.fft.rfftfreq(W, 1 / R); P = np.concatenate([abs(np.fft.rfft(x[np.arange(i, min(k, i + 2000))[:, None] * HOP + np.arange(W)] * np.hanning(W), axis=1)) ** 2 for i in range(0, k, 2000)]) / (W * W * 0.1875)
    return 10 * np.log10(np.stack([P[:, (f >= c * 2 ** (-1 / 6)) & (f < c * 2 ** (1 / 6))].sum(1) if ((f >= c * 2 ** (-1 / 6)) & (f < c * 2 ** (1 / 6))).any() else P[:, abs(f - c).argmin()] for c in THIRDS], 1) + 1e-12)
def cover(x):
    """what music hides: in its own band, ten dB less in each one above, 25 less in each one below"""
    m = bands(x); return np.max(np.stack([np.pad(m, ((0, 0), (24, 24)), constant_values=-120)[:, 24 - k:48 - k] - (10 * k if k > 0 else -25 * k) for k in range(-2, 7)]), 0)
_own = {}
def clear(name, d, pitch, hides, at, ears="ear"):
    """how far a sound stands out of the music (dB) where it is best heard, at each of these seconds of the track. Only its own bands count, in its own strong moments: within 12 dB of what the ear hears most of it (ears = "low": only its weight, under 200 Hz)"""
    key = (name, round(pitch, 2))
    if key not in _own: x = read(os.path.join(OUT, name + ".wav"))[0]; _own[key] = bands(np.interp(np.arange(0, len(x) - 1, pitch), np.arange(len(x)), x))
    b = _own[key]; curve = np.where(THIRDS < 210, 0, -200) if ears == "low" else 20 * np.log10(ear(THIRDS) * (small(THIRDS) if ears == "small" else 1)); own = b + curve; own = own > own.max() - 12; out = []
    for s in at: i = (int(s * R / HOP) + np.arange(len(b))) % len(hides); out.append((b + d - hides[i])[own].max())
    return np.array(out), THIRDS[own.any(0)]
def masks(calls, title):
    """calls: (name, dB, pitch, seconds of the track or None for sixty moments all over it)"""
    hide = {k: cover(track(f) * amp(MUSIC)) for k, f in themes().items()}; rows = {}; lost = []
    for n, d, pitch, at in calls:
        for f in ([n + str(i) for i in (1, 2, 3)] if n == "die" else [n]):
            for k, h in hide.items():
                spots = np.linspace(0, len(h) * HOP / R, 60, endpoint=False) if at is None else [at]
                for e in ("ear", "small", "low"): v, own = clear(f, d, pitch, h, spots, e); rows.setdefault((n if n != "horn" or pitch < 1.3 else "gate alarm", round(d, 1) if at is None else 0, round(pitch, 2) if at is None else 0), {}).setdefault((k, e), []).extend(v); rows[n if n != "horn" or pitch < 1.3 else "gate alarm", round(d, 1) if at is None else 0, round(pitch, 2) if at is None else 0].setdefault("own" + e, own)
    print(title + ": how far each sound stands out of the night's music in the best of its own bands, dB: in the middle / in the worst tenth of the moments | the same on a Deck | its weight alone, under 200 Hz (a small click has none, and need not). Under 0 it is covered"); print(f"{'':24s}" + "".join(f"{k:>12s}" for k in hide) + "  | " + "".join(f"{k:>12s}" for k in hide) + "  | " + "".join(f"{k:>12s}" for k in hide) + "   its own bands, Hz")
    for (n, d, pitch), v in sorted(rows.items(), key=lambda a: np.median(a[1][next(iter(hide)), "ear"])):
        md = lambda k, e: f"{np.median(v[k, e]):6.1f}/{np.percentile(v[k, e], 10):5.1f}"; own = v["ownear"]; print(f"{n:11s}" + (f"{d:6.1f} x{pitch:4.2f} " if d else f"{len(v[next(iter(hide)), 'ear']):6d} times ") + "".join(md(k, "ear") for k in hide) + "  | " + "".join(md(k, "small") for k in hide) + "  | " + "".join(md(k, "low") for k in hide) + f"   {own[0]:.0f} to {own[-1]:.0f}")
        lost += [f"{n} at {d:g} in {k}" + (" on a Deck" if e == "small" else "") for k in hide for e in ("ear", "small") if np.median(v[k, e]) < 0]
    if any(c[0] == "drum" for c in calls):          # the music's drum lies between 63 and 100 Hz. A call that is stronger there than its strokes sounds like one of them in the wrong place
        deep = lambda b: 10 * np.log10((10 ** (b[:, 1:4] / 10)).sum(1) + 1e-12); print("between 63 and 100 Hz, dB. The music's strokes, usual and strongest: " + ", ".join("%s %.0f and %.0f" % (k, *np.percentile(deep(bands(track(f) * amp(MUSIC))), (90, 99))) for k, f in themes().items()) + ". The drum calls: " + ", ".join(f"{d:.0f} x{p:.2f} {deep(_own['drum', round(p, 2)]).max() + d:.0f}" for n, d, p, at in calls if n == "drum"))
    print("covered more often than not:", ", ".join(lost) or "none")
def asked():
    """every play(name, dB, pitch) with plain numbers in the scripts, without the menu's clicks"""
    import re, glob; s = "\n".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(HERE, "../game/scripts/*.gd"))); num = r"(-?[\d.]+)(?: if [\w.]+ else (-?[\d.]+))?"; out = set()
    for a, b, d, e, p, q in re.findall(r'sfx\.play\("(\w+)"(?: if \w+ else "(\w+)")?, ' + num + "(?:, " + num + ")?", s): out |= {(a, float(d), float(p or 1)), (b or a, float(e or d), float(q or p or 1))}          # "x" if heavy else "y": both of them
    return sorted((n, d, p, None) for n, d, p in out if n not in ("click", "sell", "build", "scaffold", "dig", "crumble", "gold", "raise", "wave_clear", "victory", "defeat", "chest") and os.path.exists(os.path.join(OUT, ("die1" if n == "die" else n) + ".wav")))
if "--masks" in ARG: w = [a for a in ARG if not a.startswith("--")]; masks([c for c in asked() if not w or c[0] in w], "EVERY CALL"); sys.exit()
def fight(path):
    """the sounds of a night that was really played (tools/soundtest.sh fight) laid over each other, once with the old files and once with the new"""
    import json; q = json.load(open(path)); ev = [e for e in q["sounds"] if e[1]]; dice_ = np.random.default_rng(1); rows = {}; k = int(R * 0.125); flat = amp(NIGHT); total = {}
    for which in ("old", "new"):
        for ears in ("ear", "small"):
            curve = ear if ears == "ear" else (lambda f: ear(f) * small(f)); store = {}; mix = np.zeros(int(R * (q["secs"] + 6))); own = []
            for ms, n, d, pitch, hum in ev:
                f = n + str(dice_.integers(1, 4)) if n == "die" else n; p = os.path.join(OLD, WAS[f] + ".wav") if which == "old" and f in WAS else os.path.join(OUT, f + ".wav")
                if p not in store: store[p] = through(read(p)[0], R, curve)
                x = store[p]; x = np.interp(np.arange(0, len(x) - 1, pitch), np.arange(len(x)), x) * amp(d); i = int(ms * R / 1000); mix[i:i + len(x)] += x[: len(mix) - i]; own.append(("gate alarm" if n == "horn" and pitch > 1.3 else n, i, x))
            c = np.concatenate([[0], np.cumsum(mix ** 2)]); power = (c[k:] - c[:-k]) / k
            for n, i, x in own:
                y = mix[i:i + len(x)] - x; over = max((x[j:j + k] ** 2).sum() / ((y[j:j + k] ** 2).sum() + flat ** 2 * k) for j in range(0, max(len(x) - k // 2, 1), k // 2)); rows.setdefault(n, {}).setdefault((which, ears), []).append((loudest(x, R), 10 * np.log10(over + 1e-9)))
            busy = 10 * np.log10(power[int(R * 4):int(R * (q["secs"] - 3))] + 1e-12); total[which, ears] = [np.percentile(busy, z) for z in (50, 90, 99.5)] + [db(abs(mix).max())]
    print(f"NIGHT of day {q['day']} at {q['speed']:g}x, {q['secs']:.0f} s, at most {q['foes']} enemies; {len(ev)} sounds, no room for {len(q['sounds']) - len(ev)}. dB A in the loudest eighth of a second as played; 'over' = how far it stands above everything else in its best eighth of a second, music included (under 0: it drowns)")
    print(f"{'':12s} times   | loud before  now  | over before  now  | on a Deck: over before  now")
    for n, v in sorted(rows.items(), key=lambda a: -np.median([z[0] for z in a[1]["new", "ear"]])):
        md = lambda w, e, j: np.median([z[j] for z in v[w, e]]); print(f"{n:12s} {len(v['new', 'ear']):5d}   | {md('old', 'ear', 0):8.1f} {md('new', 'ear', 0):7.1f}  | {md('old', 'ear', 1):8.1f} {md('new', 'ear', 1):7.1f}  | {md('old', 'small', 1):8.1f} {md('new', 'small', 1):7.1f}")
    for w in ("old", "new"): print(f"all together, {w}: middle {total[w, 'ear'][0]:.1f}, loud moments {total[w, 'ear'][1]:.1f}, the loudest {total[w, 'ear'][2]:.1f} dB A; on a Deck {total[w, 'small'][0]:.1f} / {total[w, 'small'][1]:.1f} / {total[w, 'small'][2]:.1f}; the old music {NIGHT:.1f}")
    print(); masks([(n, d, p, max(ms / 1000 - 2.6, 0)) for ms, n, d, p, hum in ev], "THIS NIGHT, against the themes")          # the night's track begins 2.6 s after the horn
if "--fight" in ARG: fight(ARG[ARG.index("--fight") + 1]); sys.exit()
# ------------------------------------------------------------------ the page to listen to, and two loops that are not in the game
def loops(d):
    """eight seconds each that go round without a seam: every part is made in the circle"""
    global rng; rng = np.random.default_rng(24); n = 8.0; x = t(n); N = len(x); ring = lambda lo, hi: norm(band(noise(n), lo, hi)); turn = lambda k, p=0.0: np.sin(2 * np.pi * k * x / n + p)
    def lay(out, at, y): i = (int(at * R) + np.arange(len(y))) % N; out[i] += y
    river = 0.6 * ring(400, 3000) * (1 + 0.22 * turn(1) + 0.12 * turn(3, 1.0)) + 0.7 * ring(400, 1100) * (1 + 0.5 * turn(2, 2.0)); birds = np.zeros(N)
    for _ in range(420): m = rng.uniform(0.02, 0.06); f = rng.uniform(420, 1700); lay(river, rng.uniform(0, n), np.sin(2 * np.pi * np.cumsum(f * (1 + 0.35 * t(m) / m)) / R) * fade(m, 0.003, m / 4) * rng.uniform(0.05, 0.42))          # bubbles: without them it is only a hiss
    for at, a, b, many in ((0.7, 3300, 4100, 3), (1.9, 4400, 3500, 2), (3.4, 2700, 3300, 4), (4.6, 4200, 3700, 2), (5.8, 3000, 3900, 3), (7.2, 3600, 2600, 2)):
        for k in range(many): m = rng.uniform(0.07, 0.11); y = t(m) / m; lay(birds, at + k * 0.13, np.sin(2 * np.pi * np.cumsum(a + (b - a) * y + 120 * np.sin(2 * np.pi * 2 * y)) / R) * np.sin(np.pi * y) ** 1.5 * rng.uniform(0.6, 1.0))
    wind = ring(200, 420) * (1 + 0.5 * turn(1, 0.5)) + 0.7 * ring(330, 700) * (1 + 0.6 * turn(1, 2.2) + 0.25 * turn(3)); crickets = np.zeros(N)
    for at, long, k in ((0.4, 0.9, 1.0), (1.9, 0.7, 0.55), (3.3, 1.1, 0.8), (5.1, 0.6, 0.45), (6.4, 1.0, 0.9)): y = t(long); lay(crickets, at, k * np.sin(2 * np.pi * 4200 * y) * np.clip(np.sin(2 * np.pi * 30 * y), 0, 1) ** 1.5 * np.sin(np.pi * y / long) ** 0.5)
    level = lambda y: db(np.sqrt((y ** 2).mean())); said = []
    for name, bed, over, under in (("amb_day", river, birds, -14), ("amb_night", wind, crickets, -18)):
        y = bed + over * amp(under + level(bed) - level(over)); y *= amp(-30.0 - heard(y)); write(os.path.join(d, name + ".wav"), y); step = np.abs(np.diff(y)); k = int(R * 0.2)
        said.append(f"{name}: {len(y) / R:.1f} s, {heard(y):.1f} dB A, peak {abs(y).max():.2f}, over the seam a step of {abs(y[0] - y[-1]):.4f} (the usual step is {np.median(step):.4f}, the largest {step.max():.4f}), before it {db(np.sqrt((y[-k:] ** 2).mean())):.1f} dB, after it {db(np.sqrt((y[:k] ** 2).mean())):.1f} dB")
    print("\n".join(said))
def night(path, d, which, start, secs):
    """a piece of a played night with its music, as it was and as it is"""
    import json; q = json.load(open(path)); r_ = np.random.default_rng(1); n = int(R * (start + secs)); mix = np.zeros(n); x = t(start + secs)[:n]; day, dark = (np.resize(track(m, d), n) for m in ("music_crown", "music_grave"))
    if which == "old": mix += day * amp_line(x, (0, -17), (2.5, -60)) + dark * amp_line(x, (0, -60), (2.5, -17))
    else: late = int(2.6 * R); mix += day * amp_line(x, (0, -17), (1, -60), (1.01, -200)) + np.concatenate([np.zeros(late), dark[: n - late]]) * amp_line(x, (2.6, -37), (4.1, -17))
    for ms, k, v, pitch, hum in q["sounds"]:
        if not k or ms > (start + secs) * 1000: continue
        f = k + str(r_.integers(1, 4)) if k == "die" else k; y = read(os.path.join(OLD, WAS[f] + ".wav") if which == "old" and f in WAS else os.path.join(OUT, f + ".wav"))[0]; y = np.interp(np.arange(0, len(y) - 1, pitch), np.arange(len(y)), y) * amp(v); i = int(ms * R / 1000); mix[i:i + len(y)] += y[: max(n - i, 0)]
    mix = mix[int(start * R):]; mix[-R // 2:] *= np.linspace(1, 0, R // 2); return mix * 1.6
amp_line = lambda x, *p: 10 ** (np.interp(x, [q[0] for q in p], [q[1] for q in p]) / 20)
MOMENTS = [("Horn", "nightfall, new land, the gate", "horn", ["horn"]), ("Death", "three, by chance", "die", ["die1", "die2", "die3"]), ("Dawn", "a night is held", "dawn", ["wave_clear"]), ("Victory", "the valley is won", "victory", ["victory"]), ("Upgrade", "a tower, the castle", "upgrade", ["raise"]), ("Angel and wyrm", "they come", "orb", ["orb"]), ("Boom", "the castle falls", "boom", ["boom"]), ("Colossus", "", "quake", ["quake"]), ("Trebuchet", "the stone lands", "boulder", ["boulder"]), ("Lightning", "Wizard Spire", "lightning", ["chain"]), ("Arrow hits", "", "hit", ["hit"])]
def page():
    import base64, html; d = os.path.join(HERE, "../out/review"); a = os.path.join(d, "audio_try"); os.makedirs(a, exist_ok=True); loops(a); rows = ""
    def player(p, more=""): return f'<audio controls preload="metadata" {more} src="data:audio/wav;base64,{base64.b64encode(open(p, "rb").read()).decode()}"></audio>'
    for title, where, word, names in MOMENTS:
        was = os.path.join(OLD, WAS[names[0]] + ".wav"); o = look(was)["small"]; new = [os.path.join(OLD, "new", n + ".wav") for n in names]; gain = np.mean([look(p)["small"] for p in new]) - o
        rows += f'<tr><th>{title}<small>{where}</small></th><td>{player(was)}</td><td>{"".join(player(p) for p in new)}</td><td class="n">{gain:+.0f} dB</td><td><code>--old {word}</code></td></tr>\n'
    parts = ""; f = os.path.join(HERE, "../out/fight11.json")
    if os.path.exists(f):
        for title, at, secs in (("Nightfall", 0, 12), ("The thick of it", float(ARG[ARG.index("--at") + 1]) if "--at" in ARG else 30, 12)):
            cells = ""
            for w in ("old", "new"): p = os.path.join(a, f"night_{w}_{at:g}.wav"); write(p, night(f, a, w, at, secs)); cells += f"<td>{player(p)}</td>"
            parts += f"<tr><th>{title}<small>day 11 at 3x, 12 seconds</small></th>{cells}<td></td><td></td></tr>\n"
    for m in ("music_crown", "music_grave"):
        if os.path.exists(os.path.join(a, m + ".npy")): os.remove(os.path.join(a, m + ".npy"))
    amb = "".join(f'<tr><th>{t_}<small>{w}</small></th><td colspan="2">{player(os.path.join(a, n + ".wav"), "loop")}</td><td></td><td></td></tr>' for t_, w, n in (("Day", "river, birds", "amb_day"), ("Night", "wind, crickets", "amb_night")))
    head = '<tr><td></td><td class="h">Old</td><td class="h">New</td><td class="h n">Louder on a Deck</td><td class="h">Back to the old one</td></tr>'
    open(os.path.join(d, "listen.html"), "w", encoding="utf-8").write(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Hex Defense: sounds</title><style>
body {{ margin: 0; background: #12182c; color: #e4e6ee; font: 17px/1.4 Georgia, 'Times New Roman', serif; }} main {{ max-width: 1120px; margin: 0 auto; padding: 36px 24px 60px; }}
h1 {{ font-size: 34px; color: #fff; margin: 0 0 4px; }} h2 {{ font-size: 23px; color: #ffd777; margin: 40px 0 6px; }} p {{ margin: 0; color: #aeb6cc; }}
table {{ width: 100%; border-collapse: collapse; table-layout: fixed; }} th {{ text-align: left; font-size: 19px; color: #fff; }} tr > :first-child {{ width: 210px; }} tr > :nth-child(4) {{ width: 130px; }} tr > :nth-child(5) {{ width: 150px; }} small {{ display: block; font-weight: normal; font-size: 14px; color: #98a1ba; }}
td, th {{ padding: 9px 10px; border-bottom: 1px solid #2a3352; vertical-align: middle; }} .h {{ color: #ffd777; font-size: 15px; border-color: #6b5a2e; }} .n {{ text-align: right; white-space: nowrap; }} audio {{ display: block; width: 250px; height: 34px; margin: 3px 0; color-scheme: dark; }} code {{ font: 14px Consolas, monospace; color: #c3cbe2; white-space: nowrap; }}
</style></head><body><main><h1>Sounds, old and new</h1><p>Back to an old one: python tools/sounds.py --old horn</p>
<h2>One by one</h2><table>{head}{rows}</table>{"<h2>In a night</h2><table>" + head.replace("Louder on a Deck", "").replace("Back to the old one", "") + parts + "</table>" if parts else ""}
<h2>Not in the game</h2><p>Two loops, eight seconds each</p><table>{amb}</table></main></body></html>"""); print("out/review/listen.html", os.path.getsize(os.path.join(d, "listen.html")) // 1024, "KB")
if "--page" in ARG: page(); sys.exit()
# ------------------------------------------------------------------ the recipes
def save(name, x, rms, loop=False):
    if name in WAS: return          # made anew further down; this first one lies in audio_old
    if not loop: x[-400:] *= np.linspace(1, 0, 400)
    x = np.tanh(norm(x) * 1.4); loud = np.sqrt((x[: int(R * 0.8)] ** 2).mean()); x = x * rms / loud; top = abs(x).max()
    if top > 0.92: x *= 0.92 / top
    w = wave.open(f"{OUT}/{name}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
    f = np.fft.rfftfreq(len(x), 1 / R); p = abs(np.fft.rfft(x)) ** 2; print(f"{name:9s} {len(x) / R:.2f} s, peak {abs(x).max():.2f}, loudness {np.sqrt((x ** 2).mean()):.3f}, middle pitch {f[np.searchsorted(np.cumsum(p), p.sum() / 2)]:.0f} Hz")
def string(n, f, k=0.09): x = t(n); return sum(np.sin(2 * np.pi * f * h * x * (1 + 0.012 * np.exp(-x / 0.03))) / h ** 1.3 * np.exp(-x * h ** 0.6 / k) for h in range(1, 9))          # a thick bowstring let go
def knock(n, f, k=0.03): return sweep(n, f * 1.7, f, 0.012) * fade(n, 0.001, k) + 0.5 * band(noise(n), f * 2, f * 8) * fade(n, 0.001, k * 0.4)          # wood on wood
def rubble(n, many, lo=500, hi=2600, late=0.25):
    out = np.zeros(int(R * n))
    for i in range(many): at = min(rng.exponential(late), n - 0.06); x = band(noise(0.05), lo * rng.uniform(0.7, 1.6), hi) * fade(0.05, 0.001, rng.uniform(0.006, 0.016)); j = int(at * R); out[j:j + len(x)] += x * rng.uniform(0.3, 1.0) * np.exp(-at / 0.35)
    return out
whoosh = lambda n, lo, hi, top=0.4: band(noise(n), lo, hi) * np.sin(np.pi * np.clip(t(n) / n, 0, 1) ** top) ** 2
# the great crossbow: the string, its frame, the air behind the bolt
save("ballista", put([0, string(0.5, 74, 0.11), 1.0], [0, knock(0.2, 170, 0.045), 0.9], [0.01, whoosh(0.32, 900, 4200, 0.5), 0.5]), 0.085)
# four of them one after another, lighter
save("volley", put(*[[k, string(0.3, f, 0.06), 0.8] for k, f in ((0, 112), (0.028, 126), (0.05, 104), (0.083, 119))], *[[k, knock(0.12, f, 0.025), 0.6] for k, f in ((0, 290), (0.028, 330), (0.05, 270), (0.083, 310))], [0.02, whoosh(0.25, 1400, 5200, 0.5), 0.35]), 0.062)
# a bolt in earth and wood, trembling
x = t(0.42); save("stick", put([0, knock(0.15, 150, 0.03), 1.0], [0.012, np.sin(2 * np.pi * 205 * x) * np.exp(-x / 0.11) * (0.55 + 0.45 * np.sin(2 * np.pi * 31 * x)), 0.5]), 0.06)
# a stone the size of a head
save("stone", put([0, sweep(0.35, 130, 58, 0.03) * fade(0.35, 0.002, 0.085), 1.0], [0, band(noise(0.25), 180, 1500) * fade(0.25, 0.001, 0.045), 0.75], [0.03, rubble(0.5, 16, 600, 3000, 0.12), 0.45]), 0.10)
# and one as big as an ox: the ground answers
save("boulder", put([0, sweep(0.95, 118, 46, 0.06) * fade(0.95, 0.003, 0.26), 1.3], [0, band(noise(0.5), 90, 900) * fade(0.5, 0.002, 0.10), 0.9], [0.05, rubble(1.1, 46, 350, 2200, 0.26), 0.55], [0.04, band(noise(1.1), 55, 300) * fade(1.1, 0.05, 0.30), 0.8]), 0.17)
# the bear: a throat that growls, and the fire out of it
n = 0.95; x = t(n); f0 = 82 + 34 * np.sin(np.pi * np.clip(x / 0.6, 0, 1)) + 5 * np.sin(2 * np.pi * 23 * x); ph = np.cumsum(f0) / R; throat = np.sign(np.sin(2 * np.pi * ph)) * 0.4 + (2 * (ph % 1) - 1); throat = band(throat * (0.7 + 0.3 * np.sin(2 * np.pi * 27 * x)), 140, 620) + 0.5 * band(throat, 850, 1500)
save("roar", put([0, norm(throat) * np.minimum(x / 0.05, 1) * np.exp(-np.maximum(x - 0.25, 0) / 0.20), 0.8], [0.02, norm(band(noise(n), 120, 2400, 0.6)) * fade(n, 0.09, 0.26) * (0.8 + 0.2 * np.sin(2 * np.pi * 11 * x)), 1.0], [0, sweep(0.4, 110, 48, 0.05) * fade(0.4, 0.004, 0.11), 0.7]), 0.135)
# a mountain stamps
save("quake", put([0, sweep(1.2, 104, 42, 0.08) * fade(1.2, 0.004, 0.36), 1.4], [0, band(noise(0.3), 120, 1000) * fade(0.3, 0.001, 0.05), 0.7], [0.03, band(noise(1.2), 48, 240) * fade(1.2, 0.08, 0.34) * (0.75 + 0.25 * np.sin(2 * np.pi * 13 * t(1.2))), 1.1], [0.10, rubble(1.1, 34, 450, 2400, 0.30), 0.45]), 0.17)
# three pikes: quick air, points on hide and iron
save("poke", put(*[[k, whoosh(0.09, 1800, 6000, 0.6), 0.6] for k in (0, 0.024, 0.045)], *[[k + 0.055, knock(0.09, f, 0.014), 0.8] for k, f in ((0, 420), (0.024, 510), (0.045, 380))], [0.06, sum(np.sin(2 * np.pi * f * t(0.16)) for f in (2310, 3170, 4430)) * fade(0.16, 0.001, 0.03), 0.10]), 0.05)
# the ray of the Cathedral: a soft chord that breathes. Every part fits into the 4 seconds a whole number of times, so it goes round without a seam
n = 4.0; x = t(n); chord = sum(k * np.sin(2 * np.pi * round(f * n) / n * x + p) * (0.78 + 0.22 * np.sin(2 * np.pi * m / n * x + p)) for f, k, m, p in ((110, 0.7, 1, 0), (165, 0.6, 2, 1), (220, 1.0, 1, 2), (220.75, 0.7, 3, 3), (277.25, 0.55, 2, 4), (330, 0.6, 3, 5), (440.5, 0.32, 5, 1), (660, 0.14, 4, 2), (880.25, 0.08, 6, 3)))
air = np.fft.irfft(np.fft.rfft(noise(n)) * np.exp(-((np.fft.rfftfreq(int(R * n), 1 / R) - 2300) / 900) ** 2), int(R * n)); save("ray", chord + norm(air) * 0.35, 0.10, True)

# ------------------------------------------------------------------ 24 Dec 2026: the horn, the deaths, dawn, victory, and body for the heavy blows
# Both music tracks stand on D, so everything with a melody does too (sfx.gd, TUNED). Each has dice of its own: changing one leaves the others as they are.
import zlib
def dice(name): global rng; rng = np.random.default_rng(zlib.crc32(name.encode()))
def soft(x, secs): k = np.hanning(int(R * secs) | 1); return np.convolve(np.pad(x, len(k) // 2, "edge"), k / k.sum(), "valid")
def line(n, *points): return np.interp(t(n), [p[0] for p in points], [p[1] for p in points])
def room(x, secs, wet, lo=220, hi=2600):
    """the valley answers: noise that dies away, laid over the sound"""
    n = int(R * secs * 1.6); k = band(rng.standard_normal(n), lo, hi) * np.exp(-np.arange(n) / R / (secs / 4)); k[: int(R * 0.012)] = 0; k *= wet / np.sqrt((k ** 2).sum()); m = len(x) + n; return np.concatenate([x, np.zeros(n)]) + np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(k, m), m)
def brass(n, f, a, many=10, fall=1.0):
    """two horns side by side: harmonics that fall as 1/h; the harder they are blown, the more of the high ones come through"""
    out = np.zeros(int(R * n)); f = np.broadcast_to(f, out.shape); x = t(n); a = np.clip(a, 0, 1) * (1 + 0.03 * np.sin(2 * np.pi * 5 * x) * np.clip((x - 0.25) / 0.3, 0, 1))
    for cents, late, k in ((0, 0, 1.0), (3.5, int(0.011 * R), 0.45)):          # the second one is further away: as loud as the first they would swallow each other
        ph = 2 * np.pi * np.cumsum(f * 2 ** (cents / 1200)) / R; b = np.concatenate([np.zeros(late), a[: len(a) - late]])
        for h in range(1, many + 1): out += k * np.sin(h * ph + 1.3 * h * h) / h ** fall * b ** (1 + 0.25 * (h - 1)) * (h * f < 9000)
    return out / 1.45 + 0.05 * band(noise(n), 300, 900) / 0.2 * a * np.exp(-x / 1.5)
def bell(f, ring, n=None):
    x = t(n or ring * 2.4); return sum(k * np.sin(2 * np.pi * f * p * x + 0.4 * i) * np.exp(-x / (ring * d)) for i, (p, k, d) in enumerate(((1, 1, 0.42), (1.003, 0.35, 0.42), (2.0, 0.42, 0.26), (3.01, 0.20, 0.17), (4.17, 0.10, 0.11), (5.43, 0.05, 0.07)))) * np.minimum(x / 0.003, 1)
def glide(n, a, b, k, wide):
    """noise around a pitch that falls from a to b: a voice without a throat"""
    ph = 2 * np.pi * np.cumsum(b + (a - b) * np.exp(-t(n) / k)) / R; low = lambda: norm(band(noise(n), 1, wide)); return low() * np.cos(ph) + low() * np.sin(ph)
def shaped(x, loud, tail=400):
    """nothing under 28 Hz, no click at either end, and exactly so loud to the ear (dB A in its loudest eighth of a second)"""
    x = through(np.array(x), R, lambda f: 1 / np.sqrt(1 + (28 / np.maximum(f, 1e-3)) ** 8))[: len(x)]; x[:12] *= np.linspace(0, 1, 12); x[-tail:] *= np.linspace(1, 0, tail) ** 1.5; x -= x.mean() * np.hanning(len(x)) * 2
    for _ in range(4): x *= amp(loud - heard(x)); top = abs(x).max(); x = x if top < 0.6 else np.sign(x) * np.where(abs(x) < 0.6, abs(x), 0.6 + 0.3 * np.tanh((abs(x) - 0.6) / 0.3))
    return x
def done(name, x, loud, tail=400):
    x = shaped(x, loud, tail)
    os.makedirs(os.path.join(OLD, "new"), exist_ok=True); write(os.path.join(OLD, "new", name + ".wav"), x); shutil.copyfile(os.path.join(OLD, "new", name + ".wav"), os.path.join(OUT, name + ".wav"))
def heavy(name, body, louder, least=0.42):
    """the old blow with its bass, and a body over it that a small speaker can give back: so many dB louder to the ear than before, and at least that share of it over 250 Hz"""
    was = read(os.path.join(OLD, name + ".wav"))[0]; was = was - was.mean(); was[-600:] *= np.linspace(1, 0, 600); was = band(np.concatenate([np.zeros(R // 5), was, np.zeros(R // 5)]), 30, 9000)[R // 5 : R // 5 + len(was)]; want = heard(was) + louder; body = body * amp(want - heard(body)); g = 1.0
    while g > 0.05 and share(put([0, body, 1], [0, was, g])) < least: g *= 0.95
    print(f"{name:10s} keeps its bass at {db(g):+.1f} dB"); done(name, put([0, body, 1], [0, was, g]), want)

dice("horn"); n = 2.3; f = 147.0 * (1 + 0.5 * soft((t(n) > 0.9).astype(float), 0.03)) * (1 - 0.02 * np.exp(-t(n) / 0.05))
blow = soft(line(n, (0, 0), (0.12, 0.92), (0.5, 0.80), (0.84, 0.76), (0.89, 0.25), (0.92, 0.35), (1.02, 1.0), (1.7, 0.92), (1.95, 0.8), (2.2, 0), (n, 0)), 0.03)
done("horn", room(brass(n, f, blow), 0.9, 0.32)[: int(R * 2.5)], -18.5, 3000)
for i, (n, a, b, y, z, k) in enumerate(((0.21, 220, 90, 520, 270, 0.060), (0.18, 238, 98, 570, 330, 0.045), (0.24, 204, 84, 450, 225, 0.075)), 1):
    dice("die%d" % i); x = t(n); growl = 1 + 0.55 * np.sin(2 * np.pi * np.cumsum(line(n, (0, 125), (n, 80))) / R)
    voice = (glide(n, y, z, 0.07, 55) + 0.30 * glide(n, 2.15 * y, 2.15 * z, 0.07, 110)) * growl * fade(n, 0.018, k)
    done("die%d" % i, put([0, sweep(n, a, b, 0.03) * fade(n, 0.002, 0.034), 0.55], [0, band(noise(0.03), 250, 1100) * fade(0.03, 0.001, 0.007), 0.35], [0, voice, 0.8]), (-23.0, -23.4, -23.0)[i - 1], 500)
dice("wave_clear"); n = 1.6; swell = soft(line(n, (0, 0), (0.5, 1), (0.8, 0.9), (1.5, 0), (n, 0)), 0.2)
done("wave_clear", room(put([0, bell(440.0, 0.8), 0.85], [0.16, bell(587.33, 0.8), 0.95], [0.32, bell(739.99, 0.8), 1.0], [0.32, bell(293.66, 0.9), 0.45], [0, brass(n, 146.83, swell, 5, 1.4) + brass(n, 220.0, swell, 5, 1.4), 0.16]), 0.8, 0.25)[: int(R * 2.1)], -19.0, 6000)
dice("victory"); n = 3.4; notes = []
def blown(at, long, f, k, last=False): m = long + 0.3; a = soft(line(m, (0, 0), (0.035, 0.95), (0.12, 0.8), (long * 0.6 if last else long, 1.0 if last else 0.75), (long + (0.0 if last else 0.02), 0.85 if last else 0.6), (long + (0.3 if last else 0.08), 0), (m, 0)), 0.02); notes.append([at, brass(m, f, a, 10, 1.15), k]); notes.append([at, brass(m, f / 2 if f > 200 else f, a, 10, 1.0), k * 0.9])
blown(0, 0.14, 440.0, 0.9); blown(0.18, 0.14, 587.33, 0.9); blown(0.36, 0.14, 739.99, 0.9)
for f, k in ((880.0, 0.62), (739.99, 0.55), (587.33, 0.70), (146.83, 0.5)): blown(0.54, 2.0, f, k, True)
drum = lambda m, f: sweep(m, f * 1.25, f, 0.03) * fade(m, 0.003, 0.22) + 0.25 * band(noise(m), 120, 900) * fade(m, 0.001, 0.02)
done("victory", room(put(*notes, [0.54, drum(1.0, 73.4), 1.3], [0.36, drum(0.5, 110.0), 0.5]), 1.0, 0.28)[: int(R * 3.6)], -17.0, 8000)
dice("raise"); pluck = lambda f, k: put([0, bell(f, 0.45), 1.0], [0, knock(0.06, f, 0.012), 0.12 * k])
heavy("raise", put([0, pluck(440.0, 1), 0.85], [0.12, pluck(587.33, 1), 0.92], [0.24, pluck(880.0, 1), 0.9]), 9.8)
crack = lambda lo=300, hi=2500, k=0.05: norm(band(noise(0.25), lo, hi)) * fade(0.25, 0.001, k / 2.5)
dice("boom"); heavy("boom", put([0, crack(), 1.0], [0, sweep(0.5, 290, 140, 0.05) * fade(0.5, 0.002, 0.09), 0.5], [0.04, norm(rubble(1.0, 44, 350, 2400, 0.24)), 0.7], [0, norm(band(noise(0.9), 240, 1000)) * fade(0.9, 0.004, 0.17), 1.0]), 7.0)
dice("quake"); heavy("quake", put([0, crack(260, 1500, 0.06), 0.9], [0, sweep(0.4, 240, 120, 0.04) * fade(0.4, 0.002, 0.08), 0.5], [0.07, norm(rubble(1.1, 52, 320, 1700, 0.32)), 0.8], [0.01, norm(band(noise(1.1), 210, 640)) * fade(1.1, 0.01, 0.25) * (0.75 + 0.25 * np.sin(2 * np.pi * 13 * t(1.1))), 1.0]), 9.0)
dice("boulder"); heavy("boulder", put([0, knock(0.22, 240, 0.035), 1.0], [0, crack(280, 1400, 0.04), 0.35], [0.03, norm(rubble(1.0, 46, 400, 2400, 0.20)), 0.65]), 3.0)          # up to two a second fall in a late night: only a little louder
dice("chain"); n = 0.55; bursts = [[at, norm(band(noise(m + 0.004), 2000, 7000)) * fade(m + 0.004, 0.0005, m / 2.5), k] for at, m, k in zip(np.sort(np.concatenate([[0], 0.25 * rng.random(11) ** 1.3])), rng.uniform(0.004, 0.010, 12), np.concatenate([[1.0], rng.uniform(0.35, 0.9, 11)]))]
ph = np.cumsum(180 + 14 * np.sin(2 * np.pi * 31 * t(n))) / R; buzz = band(2 * (ph % 1) - 1, 150, 2600) * soft((rng.random(int(n * 90) + 2) > 0.35).astype(float).repeat(int(R / 90))[: int(R * n)], 0.004) * fade(n, 0.002, 0.13)
heavy("chain", put(*bursts, [0, buzz, 0.55]), 8.0)
dice("orb"); n = 0.62; star = lambda k, late=0.0: np.concatenate([np.zeros(int(late * R)), np.sin(2 * np.pi * np.cumsum(k * (480 + 720 * np.exp(-t(n) / 0.12))) / R) * fade(n, 0.010, 0.10)])[: int(R * n)]
heavy("orb", put([0, star(1) + 0.6 * star(1.004, 0.03) + 0.45 * star(1.335, 0.05) + 0.25 * star(2.01, 0.02) + 0.15 * star(2.76, 0.07), 0.45], [0, glide(n, 2600, 900, 0.12, 420) * fade(n, 0.02, 0.12), 0.75]), 7.0)          # a falling star: glass and air
dice("hit"); heavy("hit", put([0, knock(0.12, 520, 0.016), 1.0], [0, norm(band(noise(0.04), 700, 3200)) * fade(0.04, 0.0005, 0.008), 0.45]), 3.4, 0.3)
# the Red Thane: one stroke on a war drum as wide as a man is tall
dice("drum"); n = 0.62; done("drum", put([0, sweep(n, 128, 66, 0.045) * fade(n, 0.002, 0.15), 1.2], [0, sweep(0.4, 262, 158, 0.03) * fade(0.4, 0.001, 0.055), 0.5], [0, norm(band(noise(0.06), 300, 1700)) * fade(0.06, 0.0005, 0.010), 0.4], [0.004, norm(band(noise(0.4), 90, 420)) * fade(0.4, 0.004, 0.09), 0.35]), -20.0, 1200)
# ------------------------------------------------------------------ the weapons of the Thane's towers (fx_forge.gd)
def fresh(name, x, loud, tail=600): write(os.path.join(OUT, name + ".wav"), shaped(x, loud, tail)); print(f"{name:10s} {len(x) / R:.2f} s, {loud} dB A")
crackle = lambda n, many, lo=1200, hi=5200, late=0.2: norm(rubble(n, many, lo, hi, late))
clang = lambda n, f, k: sum(a * np.sin(2 * np.pi * f * p * t(n) + p) * np.exp(-t(n) / (k * d)) for p, a, d in ((1, 1, 1), (1.51, 0.55, 0.7), (2.32, 0.6, 0.55), (3.47, 0.35, 0.35), (4.93, 0.22, 0.2))) * np.minimum(t(n) / 0.002, 1)
dice("whirl"); n = 0.34; fresh("whirl", norm(band(noise(n), 500, 2300)) * (0.35 + 0.65 * np.clip(np.sin(2 * np.pi * 12 * t(n)), 0, 1)) * np.sin(np.pi * t(n) / n) ** 0.8, -30.0)
dice("chop"); fresh("chop", put([0, knock(0.2, 185, 0.035), 1.0], [0, norm(band(noise(0.08), 300, 1900)) * fade(0.08, 0.001, 0.016), 0.8], [0.004, clang(0.22, 1150, 0.035), 0.16]), -22.0)
dice("spit"); n = 0.95; x = t(n); fresh("spit", put([0, norm(band(noise(n), 220, 1500)) * fade(n, 0.05, 0.17), 1.0], [0.0, sweep(0.4, 210, 105, 0.08) * fade(0.4, 0.03, 0.1), 0.6], [0.16, norm(band(noise(0.75), 2200, 6500)) * fade(0.75, 0.10, 0.17), 0.34], [0.2, crackle(0.7, 34), 0.30]), -22.0)
dice("anvil"); fresh("anvil", put([0, sweep(0.55, 150, 62, 0.05) * fade(0.55, 0.002, 0.13), 1.1], [0, clang(0.95, 587.33, 0.20), 0.62], [0, clang(0.5, 1480, 0.06), 0.25], [0, norm(band(noise(0.1), 300, 3000)) * fade(0.1, 0.0008, 0.014), 0.9], [0.05, crackle(0.6, 26, 2200, 7000, 0.14), 0.16]), -18.5)
dice("rocket"); n = 0.7; x = t(n); fresh("rocket", put([0, norm(band(noise(n), 700, 3600)) * line(n, (0, 0), (0.02, 1), (0.2, 0.7), (n, 0)) * (0.8 + 0.2 * np.sin(2 * np.pi * 37 * x)), 1.0], [0.02, glide(n - 0.02, 620, 1300, 0.35, 260) * fade(n - 0.02, 0.05, 0.22), 0.45], [0, knock(0.1, 210, 0.02), 0.5]), -26.0)
dice("burst"); fresh("burst", put([0, sweep(0.3, 260, 105, 0.03) * fade(0.3, 0.001, 0.05), 1.0], [0, norm(band(noise(0.16), 400, 3200)) * fade(0.16, 0.0008, 0.026), 0.9], [0.10, crackle(0.6, 26, 1800, 6500, 0.14), 0.5]), -22.5)
dice("vent"); n = 1.1; x = t(n); fresh("vent", put([0, norm(band(noise(n), 70, 420)) * fade(n, 0.10, 0.27) * (0.75 + 0.25 * np.sin(2 * np.pi * 15 * x)), 1.0], [0.06, norm(band(noise(n - 0.06), 420, 1700)) * fade(n - 0.06, 0.14, 0.18), 0.7], *[[at, sweep(0.12, f * 0.6, f * 1.5, 0.05) * fade(0.12, 0.01, 0.03), 0.5] for at, f in ((0.12, 260), (0.24, 340), (0.33, 230), (0.47, 390), (0.60, 300))]), -23.0)
dice("erupt"); fresh("erupt", put([0, sweep(0.6, 230, 72, 0.09) * fade(0.6, 0.012, 0.14), 1.0], [0, norm(band(noise(0.8), 160, 1400)) * fade(0.8, 0.02, 0.14), 0.9], [0.05, crackle(0.6, 18, 700, 3000, 0.16), 0.25]), -20.0)
dice("bomb"); fresh("bomb", put([0, sweep(0.6, 190, 58, 0.05) * fade(0.6, 0.002, 0.14), 1.1], [0, norm(band(noise(0.4), 200, 1500)) * fade(0.4, 0.002, 0.07), 0.9], [0.03, norm(band(noise(0.9), 1700, 5200)) * fade(0.9, 0.08, 0.2), 0.26], [0.04, crackle(0.8, 30, 600, 3200, 0.2), 0.4]), -18.0)
dice("breath"); n = 0.95; x = t(n); fresh("breath", norm(band(noise(n), 170, 1900, 0.6)) * np.sin(np.pi * np.clip(x / n, 0, 1)) ** 0.8 * (0.86 + 0.14 * np.sin(2 * np.pi * 19 * x)) + 0.35 * norm(band(noise(n), 60, 190)) * np.sin(np.pi * x / n), -25.0)
# an arrow that glances off a breastplate: a dull plate that will not ring, no bell
dice("clank"); n = 0.22; x = t(n); plate = sum(k * np.sin(2 * np.pi * f * x + p) * np.exp(-x / d) for f, k, p, d in ((610, 1.0, 0, 0.035), (985, 0.7, 1, 0.028), (1530, 0.5, 2, 0.020), (2410, 0.35, 3, 0.012), (3370, 0.2, 4, 0.008)))
done("clank", put([0, plate * np.minimum(x / 0.0008, 1), 0.8], [0, norm(band(noise(0.05), 900, 4200)) * fade(0.05, 0.0005, 0.007), 0.5]), -21.0)
# ------------------------------------------------------------------ the three great foes of night fifty (scripts/boss)
def throat(n, lo, hi, shake, top=1700):
    """a chest as large as a barn: a sawtooth between two pitches with a rattle in it, and the breath over it"""
    x = t(n); f0 = lo + (hi - lo) * np.sin(np.pi * np.clip(x / (n * 0.7), 0, 1)) + 4 * np.sin(2 * np.pi * shake * x); ph = np.cumsum(f0) / R; v = np.sign(np.sin(2 * np.pi * ph)) * 0.4 + (2 * (ph % 1) - 1); r = 0.62 + 0.38 * np.sin(2 * np.pi * (shake + 6) * x)
    return norm(band(v * r, 90, 560)) + 0.55 * norm(band(v * r, 560, top)) + 0.55 * norm(band(noise(n), 260, 2600, 0.6)) * r
dice("hollow_enter"); n = 2.6; dread = soft(line(n, (0, 0), (0.25, 0.9), (0.9, 0.8), (1.05, 0.3), (1.2, 1.0), (2.1, 0.7), (n, 0)), 0.05); fresh("hollow_enter", room(put([0, brass(n, 73.42, dread, 12, 0.85), 0.8], [0, brass(n, 77.78, dread, 9, 1.0), 0.45], [1.0, sweep(1.1, 110, 44, 0.08) * fade(1.1, 0.003, 0.30), 1.2], [1.0, clang(1.4, 146.8, 0.45), 0.55], [1.0, crack(260, 1700, 0.06), 0.7]), 1.1, 0.35)[: int(R * 3.0)], -17.5, 5000)
dice("hollow_crown"); fresh("hollow_crown", room(put([0, crack(500, 4200, 0.05), 0.8], [0, clang(1.2, 311.1, 0.35), 0.8], [0.09, clang(1.0, 466.2, 0.22), 0.45], [0.16, clang(0.6, 830.6, 0.10), 0.3], [0.05, crackle(0.9, 30, 1500, 6500, 0.2), 0.35]), 0.8, 0.25)[: int(R * 1.7)], -20.0, 3000)
dice("wyrm_roar"); n = 2.1; env = soft(line(n, (0, 0), (0.12, 0.9), (0.8, 1.0), (1.3, 0.7), (n, 0)), 0.05); fresh("wyrm_roar", room(throat(n, 58, 128, 21) * env + 0.3 * norm(band(noise(n), 40, 130)) * env, 1.2, 0.30)[: int(R * 2.8)], -16.5, 6000)
dice("wyrm_fire"); n = 1.5; x = t(n); env = soft(line(n, (0, 0), (0.08, 1), (0.9, 0.85), (n, 0)), 0.04); fresh("wyrm_fire", put([0, norm(band(noise(n), 110, 1500, 0.6)) * env * (0.82 + 0.18 * np.sin(2 * np.pi * 17 * x)), 1.0], [0, norm(band(noise(n), 1600, 5200)) * env, 0.22], [0.1, crackle(1.3, 60, 900, 4200, 0.5), 0.35]), -21.0)
dice("mother_hiss"); n = 1.7; env = soft(line(n, (0, 0), (0.1, 0.8), (0.35, 0.4), (0.6, 1), (1.0, 0.8), (n, 0)), 0.05); rasp = np.clip(np.sin(2 * np.pi * np.cumsum(line(n, (0, 24), (n, 38))) / R), 0, 1) ** 0.6
fresh("mother_hiss", room(put([0, norm(band(noise(n), 1500, 6200)) * env * (0.35 + 0.65 * rasp), 0.75], [0, glide(n, 520, 250, 0.7, 60) * env, 0.75], [0, glide(n, 551, 262, 0.7, 45) * env, 0.45], [0, *[k for k in [put(*[[at, knock(0.06, f, 0.010), 0.8] for at, f in zip(np.arange(8) * 0.17 + 0.05, (720, 560, 820, 610, 700, 540, 860, 600))])]], 0.45]), 0.9, 0.25)[: int(R * 2.2)], -19.5, 4000)
dice("mother_web"); n = 0.5; fresh("mother_web", put([0, whoosh(0.4, 900, 4800, 0.5), 0.8], [0.02, string(0.45, 196, 0.10), 0.35], [0.2, norm(band(noise(0.25), 300, 1500)) * fade(0.25, 0.004, 0.05), 0.6]), -24.5)
dice("mother_sac"); fresh("mother_sac", put([0, sweep(0.25, 300, 120, 0.04) * fade(0.25, 0.002, 0.05), 0.9], [0, norm(band(noise(0.2), 350, 2200)) * fade(0.2, 0.002, 0.035), 0.8], [0.06, crackle(0.5, 22, 1400, 4800, 0.12), 0.4]), -24.0)
if "--dry" not in ARG: bring_in()
