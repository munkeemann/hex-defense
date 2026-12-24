"""Cuts art/music/<name>.mp3 (tools/make_music.py) into two loops without a seam, day and night. The night of The Mill Wheel gets its drums here (tools/drums.py). Run by Blender's Python, which reads and writes music:
  blender -b --factory-startup --python tools/loop_music.py -- wheel <seconds of the first half> <out folder> [ogg|mp3] [plain: without drums] [day|night: only this one]
ogg: the loop itself, for the game, as loud as the two tracks the game began with: blender ... -- wheel 60 game/assets/audio/music_ ogg (a name that ends in _ goes before the file). mp3: with half a second of it before and after, for a page that jumps from L + 0.25 s back to 0.25 s."""
import aud, os, re, struct, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import drums
ARG = sys.argv[sys.argv.index("--") + 1:]; more = ARG[3:]; n, half, out = ARG[:3]; half = float(half); kind = "mp3" if "mp3" in more else "ogg"; os.makedirs(os.path.dirname(out) if out.endswith("_") else out, exist_ok=True)
s = aud.Sound(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art", "music", n + ".mp3")); R = int(s.specs[0]); P = s.data().astype(np.float32); m = P.mean(1); L = len(m) / R
LEVEL = {"day": -11.7, "night": -12.3} if kind == "ogg" else {"day": -15.0, "night": -15.0}          # LUFS: music_crown and music_grave as the game had them; the page is quieter
UNDER = 1.5          # the drums stand this many dB under the players, both measured as ears do (LUFS)
def lufs(x):
	"""how loud it is to an ear (ITU BS.1770), the circle closed"""
	z = np.exp(-2j * np.pi * np.fft.rfftfreq(len(x), 1 / R) / 48000); k = int(0.4 * R)
	h = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z * z) / (1 - 1.69065929318241 * z + 0.73248077421585 * z * z) * (1 - 2 * z + z * z) / (1 - 1.99004745483398 * z + 0.99007225036621 * z * z)
	y = np.fft.irfft(np.fft.rfft(x, axis=0) * h[:, None], len(x), axis=0); e = np.array([(y[i:i + k] ** 2).mean(0).sum() for i in range(0, len(y) - k, k // 4)]); db = lambda v: -0.691 + 10 * np.log10(v + 1e-12); return db(e[db(e) > db(e.mean()) - 10].mean())
def tame(x, top=0.89):
	"""holds the peaks down, 4 ms ahead of them and soft, so that nothing clips or crackles"""
	k = int(0.004 * R); g = np.minimum(1, top / np.maximum(np.abs(x).max(1), 1e-9)); g = np.concatenate([g[-3 * k:], g, g[:3 * k]])
	low = g.copy(); step = 1
	while step <= k: low = np.minimum(low, np.minimum(np.roll(low, step), np.roll(low, -step))); step *= 2          # the least of its neighbours
	w = np.hanning(2 * k + 1); return x * np.convolve(low, w / w.sum(), "same")[3 * k:-3 * k, None]
CRC = []
for i in range(256):
	r = i << 24
	for _ in range(8): r = (r << 1 ^ 0x04c11db7 if r & 0x80000000 else r << 1) & 0xffffffff
	CRC.append(r)
def ends_at(f, n):
	"""the writer spoils the last hundred samples of an ogg, a click in every round: so a little more is written, and the last page says that the music ends after n. The engine plays the little more all the same: it is the loop's first notes again, so the next round starts behind them (loop_offset in the .import file)"""
	b = bytearray(open(f, "rb").read()); at = []; i = 0
	while i < len(b): at.append(i); i += 27 + b[i + 26] + sum(b[i + 27:i + 27 + b[i + 26]])
	assert struct.unpack_from("<q", b, at[-2] + 6)[0] < n < struct.unpack_from("<q", b, at[-1] + 6)[0], "the end does not lie in the last page"
	struct.pack_into("<qIII", b, at[-1] + 6, n, *struct.unpack_from("<II", b, at[-1] + 14), 0); r = 0
	for x in b[at[-1]:]: r = (r << 8 & 0xffffffff) ^ CRC[r >> 24 ^ x]
	struct.pack_into("<I", b, at[-1] + 22, r); open(f, "wb").write(b)
	more_ = (len(aud.Sound(f).data()) - n - 128 + 0.5) / R; print("loop_offset=%.6f" % more_); i = f + ".import"          # this reader gives 128 samples more than the engine; half a sample against rounding
	if os.path.exists(i): x = open(i, encoding="utf-8", newline="").read(); open(i, "w", encoding="utf-8", newline="").write(re.sub(r"loop_offset=[\d.]+", "loop_offset=%.6f" % more_, x))
H = R // 100; N = 2048; k = (len(m) - N) // H; w = np.hanning(N).astype(np.float32); S = np.concatenate([np.abs(np.fft.rfft(m[np.arange(i, min(k, i + 2000))[:, None] * H + np.arange(N)] * w, axis=1)) for i in range(0, k, 2000)])
e = np.unique(np.geomspace(2, N // 2, 49).astype(int)); F = np.log1p(10 * np.stack([S[:, a:b].sum(1) for a, b in zip(e[:-1], e[1:])], 1)); F -= F.mean(0); M = 200          # two seconds on either side must sound alike
for name, t0, t1 in (("day", 2.5, half - 0.5), ("night", half + 5.0, L - 0.7)):          # the drums come in during the first seconds of the night
	if {"day", "night"} & set(more) and name not in more: continue
	best = (-2, 0, 0)
	for a in range(int(t0 * 100), int((t0 + 12) * 100), 10):
		if a >= int((t0 + 5) * 100) and best[0] > 0.7: break          # nothing good near the start: look further in, it gets shorter
		r = F[a - M:a + M].ravel(); r = r / np.linalg.norm(r)
		for b in range(int(t1 * 100) - M - 1200, int(t1 * 100) - M, 2):
			q = F[b - M:b + M].ravel(); v = float(r @ q) / (np.linalg.norm(q) + 1e-9)
			if v > best[0]: best = (v, a, b)
	v, a, b = best; A, B = a * H, b * H; near = P[A - R // 4:A + R // 4].mean(1); off = max(range(-H, H + 1, 4), key=lambda d: float(near @ P[B + d - R // 4:B + d + R // 4].mean(1))); B += off          # to the wave
	X = int(0.35 * R); t = np.linspace(0, np.pi / 2, X, dtype=np.float32)[:, None]; c = P[A:B].copy(); c[-X:] = P[B - X:B] * np.cos(t) ** 2 + P[A - X:A] * np.sin(t) ** 2; beat = ""
	if name == "night" and n in drums.EIGHTH and "plain" not in more:
		d, hits, start = drums.lay(m, R, n, A, len(c)); d *= 10 ** ((lufs(c) - UNDER - lufs(d)) / 20); c = np.roll(c + d, -start, 0); beat = ", %d strokes" % len(hits)
	c *= 10 ** ((LEVEL[name] - lufs(c)) / 20); raw = np.abs(c).max()
	for _ in range(3): c = tame(c * 10 ** ((LEVEL[name] - lufs(c)) / 20))
	jump = np.abs(c[0] - c[-1]).max() / (np.abs(np.diff(c[:, 0])).max() + 1e-9); size = len(c) / R; loud = lufs(c)
	c = np.concatenate([c[-R // 2:], c, c[:R // 2]] if kind == "mp3" else [c, c[:1500]])
	f = "%s%s_%s.%s" % (out if out.endswith("_") else os.path.join(out, ""), n, name, kind); d = aud.Sound.buffer(np.ascontiguousarray(c, np.float32), R)
	d.write(f, R, aud.CHANNELS_STEREO, aud.FORMAT_FLOAT32 if kind == "ogg" else aud.FORMAT_S16, aud.CONTAINER_OGG if kind == "ogg" else aud.CONTAINER_MP3, aud.CODEC_VORBIS if kind == "ogg" else aud.CODEC_MP3, 128000)
	if kind == "ogg": ends_at(f, len(c) - 1500)
	print("LOOP %s_%s length %.4f alike %.3f seam %.2f, %.1f LUFS, top %.2f (%.2f before it was tamed)%s, %d KB" % (n, name, size, v, jump, loud, np.abs(c).max(), raw, beat, os.path.getsize(f) // 1024))
