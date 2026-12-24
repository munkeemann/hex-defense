"""Cuts art/music/<name>.mp3 (tools/make_music.py) into two loops without a seam, day and night, equally loud. Run by Blender's Python, which reads and writes music:
  blender -b --factory-startup --python tools/loop_music.py -- wheel <seconds of the first half> <out folder> [ogg|mp3]
ogg: the loop itself, for the game. mp3: with half a second of it before and after, for a page that jumps from L + 0.25 s back to 0.25 s."""
import aud, os, sys, numpy as np
n, half, out, kind = (sys.argv[sys.argv.index("--") + 1:] + ["ogg"])[:4]; half = float(half); os.makedirs(out, exist_ok=True)
s = aud.Sound(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art", "music", n + ".mp3")); R = int(s.specs[0]); P = s.data().astype(np.float32); m = P.mean(1); L = len(m) / R
H = R // 100; N = 2048; k = (len(m) - N) // H; w = np.hanning(N).astype(np.float32); S = np.concatenate([np.abs(np.fft.rfft(m[np.arange(i, min(k, i + 2000))[:, None] * H + np.arange(N)] * w, axis=1)) for i in range(0, k, 2000)])
e = np.unique(np.geomspace(2, N // 2, 49).astype(int)); F = np.log1p(10 * np.stack([S[:, a:b].sum(1) for a, b in zip(e[:-1], e[1:])], 1)); F -= F.mean(0); M = 200          # two seconds on either side must sound alike
for name, t0, t1 in (("day", 2.5, half - 0.5), ("night", half + 5.0, L - 0.7)):          # the drums come in during the first seconds of the night
	best = (-2, 0, 0)
	for a in range(int(t0 * 100), int((t0 + 5) * 100), 10):
		r = F[a - M:a + M].ravel(); r = r / np.linalg.norm(r)
		for b in range(int(t1 * 100) - M - 1200, int(t1 * 100) - M, 2):
			q = F[b - M:b + M].ravel(); v = float(r @ q) / (np.linalg.norm(q) + 1e-9)
			if v > best[0]: best = (v, a, b)
	v, a, b = best; A, B = a * H, b * H; near = P[A - R // 4:A + R // 4].mean(1); off = max(range(-H, H + 1, 4), key=lambda d: float(near @ P[B + d - R // 4:B + d + R // 4].mean(1))); B += off          # to the wave
	X = int(0.35 * R); t = np.linspace(0, np.pi / 2, X, dtype=np.float32)[:, None]; c = P[A:B].copy(); c[-X:] = P[B - X:B] * np.cos(t) ** 2 + P[A - X:A] * np.sin(t) ** 2
	c *= 10 ** (-18 / 20) / np.sqrt((c ** 2).mean()); top = np.abs(c).max()
	if top > 0.89: c = np.where(np.abs(c) > 0.7, np.sign(c) * (0.7 + 0.19 * np.tanh((np.abs(c) - 0.7) / 0.19)), c)
	jump = np.abs(c[0] - c[-1]).max() / (np.abs(np.diff(c[:, 0])).max() + 1e-9); size = len(c) / R
	if kind == "mp3": c = np.concatenate([c[-R // 2:], c, c[:R // 2]])
	f = os.path.join(out, "%s_%s.%s" % (n, name, kind)); d = aud.Sound.buffer(np.ascontiguousarray(c, np.float32), R)
	d.write(f, R, aud.CHANNELS_STEREO, aud.FORMAT_FLOAT32 if kind == "ogg" else aud.FORMAT_S16, aud.CONTAINER_OGG if kind == "ogg" else aud.CONTAINER_MP3, aud.CODEC_VORBIS if kind == "ogg" else aud.CODEC_MP3, 128000)
	print("LOOP %s_%s length %.4f alike %.3f seam %.2f top %.2f, %d KB" % (n, name, size, v, jump, top, os.path.getsize(f) // 1024))
