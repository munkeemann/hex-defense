"""Drums for a night, made of noise and sine waves (numpy, no credits) and laid on the beat of a recording: tools/loop_music.py mixes them under the night of The Mill Wheel.
  a frame drum on D, a tabor with its gut snare, a tambourine, hand claps, all in one small room; every stroke a little different
The recording is played by "people": its eighths wander by some 30 ms. So the beat is followed through the whole take, never counted from the start."""
import numpy as np
EIGHTH = {"wheel": 3.2}          # eighths in a second: 96 quarters in a minute. Only what stands here gets drums
CYCLE = 12          # the riff of the night goes round in twelve eighths. The players strike hardest on 2 5 8 11, with a short one before each (1 4 7 10): da-DUM, da-DUM
# who strikes where (in eighths of the cycle) and how hard. A turn is what is played in four cycles; claps join in the second half of it, the last bar of it runs
FRAME = {2: 1.0, 5: 0.5, 8: 0.86, 11: 0.56}
TABOR = {1: 0.5, 4: 0.55, 5: 0.95, 7: 0.5, 10: 0.6, 11: 1.0}
JINGLE = {1: 0.6, 2: 0.95, 3.5: 0.3, 4: 0.6, 5: 1.0, 6.5: 0.3, 7: 0.6, 8: 0.95, 9.5: 0.3, 10: 0.65, 11: 1.0}
CLAP = {5: 0.8, 11: 1.0}
RUN = {6.5: 0.45, 7: 0.6, 8: 0.8, 8.5: 0.5, 9.5: 0.6, 10: 0.75, 10.5: 0.65, 11: 1.0, 11.5: 0.55}
def onsets(m, R, lo=0, hi=16000, H=110, N=1024):
	"""how much new sound begins, every 2.5 ms: (times, strength)"""
	k = (len(m) - N) // H; w = np.hanning(N); f = np.fft.rfftfreq(N, 1 / R); s = (f >= lo) & (f < hi)
	S = np.concatenate([np.log1p(20 * np.abs(np.fft.rfft(m[np.arange(i, min(k, i + 4000))[:, None] * H + np.arange(N)] * w, axis=1))[:, s]) for i in range(0, k, 4000)])
	return (np.arange(k) * H + N / 2) / R, np.concatenate([np.zeros(3), np.maximum(S[3:] - S[:-3], 0).sum(1)])
def beat(m, R, rate):
	"""the time of every eighth: k -> seconds. The phase of the eighths in six seconds around each moment"""
	t, o = onsets(m, R); u = np.arange(0.0, len(m) / R, 1.0); p = []
	for c in u: s = abs(t - c) < 3; x = (o[s] - o[s].mean()) * np.hanning(s.sum()); p.append(-np.angle((x * np.exp(-2j * np.pi * t[s] * rate)).sum()))
	p = np.unwrap(p) / (2 * np.pi * rate)
	def at(k):
		q = np.asarray(k) / rate; x = q
		for _ in range(4): x = q + np.interp(x, u, p)
		return x
	return at
def peaks(t, o, at, reach=0.045):
	"""where the strokes nearest to these times really lie, and how strong they are"""
	r = [(lambda s: (t[s][o[s].argmax()], o[s].max()))(abs(t - a) < reach) for a in at]; return np.array(r).T
def lay(m, R, name, A, n):
	"""the drums for n samples of the take m from sample A on, a circle: (left and right, seconds of the strokes in it, where the loop should begin)"""
	rate = EIGHTH[name]; at = beat(m, R, rate); rng = np.random.default_rng(96); T = lambda s: np.arange(int(s * R)) / R
	k0 = int(np.ceil((A / R - at(0)) * rate)) - 2
	while at(k0) < A / R: k0 += 1
	many = int(round(n / R * rate)); t, o = onsets(m, R); main = np.array([k for k in range(k0, k0 + many) if k % 3]); lean = float(np.median(peaks(t, o, at(main))[0] - at(main)))          # the strokes lie this far beside the smooth beat
	def noise(s, lo, hi): x = rng.standard_normal(int(s * R)); f = np.fft.rfftfreq(len(x), 1 / R) + 1e-6; x = np.fft.irfft(np.fft.rfft(x) / (1 + (lo / f) ** 4) / (1 + (f / hi) ** 4), len(x)); return x / np.abs(x).max()
	def skin(s, f, k, bend, parts):
		"""a round skin: its overtones are no multiples, the high ones die first, a hard stroke starts a little sharp"""
		x = T(s); ph = 2 * np.pi * np.cumsum(f * (1 + bend * np.exp(-x / 0.03))) / R; return sum(a * np.sin(ph * r + rng.uniform(0, 0.5)) * np.exp(-x / (k / r ** 1.1)) for r, a in parts) * np.minimum(x / 0.0012, 1)
	def frame(v): d = skin(0.8, 73.4 * rng.uniform(0.99, 1.01), 0.24, 0.10 * v, ((1, 1), (1.59, 0.62 * rng.uniform(0.8, 1.2)), (2.14, 0.42), (2.65, 0.28), (3.16, 0.20), (4.06, 0.13))); h = noise(0.05, 250, 2400) * np.exp(-T(0.05) / 0.009); d[:len(h)] += 0.55 * v * h; return d
	def tabor(v): d = skin(0.3, 196 * rng.uniform(0.985, 1.015), 0.07, 0.06 * v, ((1, 0.8), (1.59, 0.5), (2.14, 0.4), (2.92, 0.25))); s = noise(0.3, 1300, 7000) * np.exp(-T(0.3) / (0.028 + 0.02 * v)); c = noise(0.02, 700, 5000) * np.exp(-T(0.02) / 0.004); d[:len(s)] += 0.55 * v * s; d[:len(c)] += 0.6 * c; return d
	def jingle(v):
		d = np.zeros(int(0.32 * R))
		for j in range(5):          # five pairs of little plates, each with its own ring, none quite together
			x = T(0.3); i = int(rng.exponential(0.004) * R); i = min(i, int(0.016 * R)); d[i:i + len(x)] += sum(rng.uniform(0.3, 1) * np.sin(2 * np.pi * f * rng.uniform(0.97, 1.03) * x + rng.uniform(0, 6)) for f in (4300, 5650, 6900, 8200, 9700, 11600)) * np.exp(-x / rng.uniform(0.025, 0.06)) * np.minimum(x / 0.0005, 1)
		h = noise(0.04, 3500, 12000) * np.exp(-T(0.04) / 0.008); d[:len(h)] += 1.6 * h; return d / 7
	def clap(v):
		d = np.zeros(int(0.25 * R))
		for j in range(4): h = noise(0.12, 800 * rng.uniform(0.9, 1.2), 3200) * np.exp(-T(0.12) / rng.uniform(0.009, 0.02)); i = int(rng.uniform(0, 0.014) * R); d[i:i + len(h)] += h * rng.uniform(0.6, 1)          # four people
		return d / 2
	dry = np.zeros((n, 2), np.float64); strokes = {}; kit = ((frame, FRAME, 0.62, 0.0), (tabor, TABOR, 0.40, -0.25), (jingle, JINGLE, 0.36, 0.35), (clap, CLAP, 0.34, 0.1))
	first = k0 + (1 - k0) % CYCLE; turns = max(1, many // CYCLE)          # the first whole cycle: there the loop begins, with the short stroke before the DUM
	for c in range(turns):
		for play, where, loud, side in kit:
			run = c % 4 == 3 and play is tabor
			if play is clap and c % 4 < 2: continue
			for e, v in ({**{a: b for a, b in where.items() if a < 6}, **RUN} if run else where).items():
				v *= rng.uniform(0.9, 1.08); s = float(at(first + c * CYCLE + e - 1)) + lean + rng.normal(0, 0.0025); i = int(round(s * R)) - A; y = play(v) * v * loud; j = (i + np.arange(len(y))) % n; strokes.setdefault((c, e), i % n)
				for ch, g in ((0, np.sqrt((1 - side) / 2)), (1, np.sqrt((1 + side) / 2))): np.add.at(dry[:, ch], j, y * g * np.sqrt(2))
	x = T(0.45); out = dry.copy()          # the room: early walls and a short tail, in the circle too
	for ch in (0, 1): h = rng.standard_normal(len(x)) * np.exp(-x / 0.085) * (x > 0.007); h = np.convolve(h, np.ones(5) / 5, "same"); h *= 0.32 / np.sqrt((h ** 2).sum()); out[:, ch] += np.fft.irfft(np.fft.rfft(dry[:, ch]) * np.fft.rfft(h, n), n)
	top = 0.42 * np.abs(out).max(); out = np.tanh(out / top) * top          # a hard hand on a soft skin: the peaks give way before they push the players down
	return out.astype(np.float32), np.array(sorted((i / R, e, c) for (c, e), i in strokes.items())), (int(round((float(at(first)) + lean - 0.03) * R)) - A) % n
