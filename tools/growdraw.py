"""OLD LAND (rules 3): draws tools/grow.py, only for the old paintings of tools/round7.py. All cards of today from above: tools/growstat.sh draw.
Exact block pictures of the growing valley, processor only (10-25 s each): python tools/growdraw.py what [seed] [pieces] [player]   -> out/*.png
what: hero | arm (low view up the newest arm) | game (steep game camera) | map (from above, quick) | maps (six runs from above) | choose | sheet
How: PIL draws the NUMBER of every visible face (far to near), then numpy works out for every picture point where it lies in the world and lights it: sun, soft shadow, sky, stone, turf, water, mist."""
import math, os, sys, time, warnings; warnings.filterwarnings("ignore")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grow as G
from grow import FX, FZ, NB, NN, S3, STEP
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out"); os.makedirs(OUT, exist_ok=True)
f32 = np.float32; V = lambda *a: np.array(a, f32); rgb = lambda *a: np.array(a, f32) / 255
CO = [(math.cos(i * math.pi / 3), math.sin(i * math.pi / 3)) for i in range(6)]; FACE = [(5, 4), (0, 5), (1, 0), (2, 1), (3, 2), (4, 3)]; NOR = np.array([(0, -1), (S3 / 2, -.5), (S3 / 2, .5), (0, 1), (-S3 / 2, .5), (-S3 / 2, -.5)], f32); AP = S3 / 2; WY = -.42          # corners and outward side d; water level
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); FONT = lambda n, b=True: ImageFont.truetype("C:/Windows/Fonts/%s.ttf" % ("segoeuib" if b else "segoeui"), n)
# ---------------- noise that repeats: one big sheet, looked up at any size
def _sheet(beta, seed, n=1024):
    r = np.random.default_rng(seed); k = np.fft.fftfreq(n); q = np.hypot(k[:, None], k[None]); q[0, 0] = 1; a = np.fft.ifft2(np.exp(2j * np.pi * r.random((n, n))) * q ** -beta * (q > 2.5 / n)).real; return ((a - a.mean()) / a.std()).astype(f32)
_N = {}
def noise(x, y, size, kind=0):          # about -2..2; size: how many units until it repeats
    if kind not in _N: _N[kind] = _sheet((1.6, .9, 1.25)[kind], 5 + kind)
    return _N[kind][(y * (1024 / size)).astype(np.int32) & 1023, (x * (1024 / size)).astype(np.int32) & 1023]
TOPS = np.stack([rgb(134, 184, 76), rgb(84, 146, 68), rgb(224, 182, 70), rgb(142, 106, 86), rgb(164, 161, 184), rgb(255, 253, 255) * 1.06])
LIGHTS = dict(dusk=dict(el=.36, sun=V(2.50, 1.92, 1.14), sky=V(.52, .52, .76), fog=(rgb(255, 230, 172), rgb(236, 186, 184)), reach=175., power=1.5),
              day=dict(el=.95, az=V(-.72, .69), sun=V(1.12, .95, .68), sky=V(.43, .50, .69), fog=(rgb(222, 224, 236), rgb(222, 224, 236)), reach=900., power=1.),
              studio=dict(el=.80, az=V(-.80, -.35), sun=V(1.40, 1.12, .78), sky=V(.50, .52, .72), fog=(rgb(233, 226, 226), rgb(233, 226, 226)), reach=9000., power=1.))
# materials of a face
TOP, SIDE, WATER, THING, ROAD, HILL, GLOW, BLADE = range(8)

class Stage:
    """What is shown: pieces of land (each with an offset, so pieces can float) and the things that stand on them."""
    def __init__(s): s.g = []; s.n = 0
    def land(s, run, ids, L, K, mist=None, off=(0, 0, 0), depth=None, roads=(), towers=(), gates=(), peaks=()):
        col = np.full(NN, -1, np.int32); col[ids] = np.arange(len(ids)) + s.n; lv = L[ids]; wet = lv < 0; hi = np.isin(K[ids], (G.TARN, G.BROOK, G.FALL)); y = np.where(wet, WY, lv * STEP) - np.where(hi, .16, 0); Y = np.full(NN, np.nan); Y[ids] = y; nb = Y[NB[ids]]; low = np.nan if depth is None else np.asarray(depth)[:, None] if np.ndim(depth) else depth
        s.g.append(dict(run=run, ids=ids, first=s.n, col=col, x=FX[ids] + off[0], z=FZ[ids] + off[2], y=y + off[1], lev=lv, kind=K[ids], nb=(np.where(np.isnan(nb), y[:, None] - 5 if depth is None else low, nb) + off[1]), wet=wet | hi, nwet=((L[NB[ids]] < 0) | np.isin(K[NB[ids]], (G.TARN, G.BROOK, G.FALL))) & (col[NB[ids]] >= 0), deep=(lv < -1) | (K[ids] == G.TARN), mist=np.zeros(len(ids), f32) if mist is None else mist, off=off, roads=roads, towers=dict(towers), gates=set(gates), peaks=dict(peaks))); s.n += len(ids); return s

def prism(x, z, y0, y1, r0, r1, col, n=8, turn=0.0, cap=True, glow=0.0, sx=1.0):
    a = np.arange(n) * 2 * math.pi / n + turn; c, q = np.cos(a), np.sin(a); lo = np.stack([x + r0 * c * sx, np.full(n, y0), z + r0 * q], 1); up = np.stack([x + r1 * c * sx, np.full(n, y1), z + r1 * q], 1); o = []
    for k in range(n):
        b = (k + 1) % n; m = a[k] + math.pi / n; h = max(1e-3, y1 - y0); v = np.array((math.cos(m) / sx, (r0 - r1) / h, math.sin(m))); o.append(([lo[k], lo[b], up[b], up[k]] if r1 > .02 else [lo[k], lo[b], up[k]], v / np.linalg.norm(v), col, glow))
    if cap and r1 > .05: o.append((list(up), np.array((0, 1., 0)), col, glow))
    return o
def ball(x, y, z, r, col, n=7, m=4, ry=None, jit=0.0, seed=0):
    ry = ry or r; q = np.random.default_rng(seed); th = np.linspace(-.5, .5, m + 1) * math.pi; R = 1 + jit * q.uniform(-1, 1, (m + 1, n)); R[0] = R[0, 0]; R[-1] = R[-1, 0]; P = np.array([[(x + r * R[i, k] * math.cos(t) * math.cos(2 * math.pi * k / n + .4 * i), y + ry * R[i, k] * math.sin(t), z + r * R[i, k] * math.cos(t) * math.sin(2 * math.pi * k / n + .4 * i)) for k in range(n)] for i, t in enumerate(th)]); o = []
    for i in range(m):
        for k in range(n):
            a, b, c, d = P[i, k], P[i, (k + 1) % n], P[i + 1, (k + 1) % n], P[i + 1, k]
            for t in ((a, b, c), (a, c, d)):
                v = np.cross(t[2] - t[0], t[1] - t[0]); l = np.linalg.norm(v)
                if l > 1e-6: o.append((list(t), v / l, col, 0.0))
    return o
def quad(p, n, col, glow=0.0): return ([np.array(a, float) for a in p], np.array(n, float), col, glow)
STONE, ROOF, DARK = rgb(236, 230, 226), rgb(38, 66, 184), rgb(46, 34, 48)
def things(k, x, y, z, v, near, big):          # the parts of what stands on a hexagon: [(distance key point, faces)]
    r = np.random.default_rng(v); o = []; add = lambda f, a=x, b=z: o.append((a, b, f))
    if k == G.FOREST:
        for _ in range(3 if near < 130 else 2):
            a, b, h, w = x + r.uniform(-.62, .62), z + r.uniform(-.62, .62), r.uniform(1.7, 3.0), r.uniform(.50, .68); c = rgb(34, 96, 62) * r.uniform(.8, 1.2) + V(.02, .03, 0) * r.uniform(0, 1.5); t = r.uniform(0, 1)
            f = prism(a, b, y + h * .10, y + h * .55, w, w * .28, c * .85, 7, t, False) + prism(a, b, y + h * .38, y + h * .80, w * .74, w * .18, c, 7, t + .4, False) + prism(a, b, y + h * .64, y + h, w * .48, 0, c * 1.12, 7, t, False) if near < 80 else prism(a, b, y + .1, y + h * .6, w, w * .3, c * .9, 6, t, False) + prism(a, b, y + h * .45, y + h, w * .66, 0, c * 1.1, 6, t, False); add(f, a, b)
    elif k == G.OAK:
        add(prism(x, z, y, y + 3.0, .85, .5, rgb(112, 78, 58), 9))
        for a, b, h, q in ((-1.9, -.9, 4.0, 1.75), (1.9, -1.0, 4.2, 1.75), (0, -1.5, 5.4, 2.0), (-1.3, .9, 3.7, 1.7), (1.4, .9, 3.8, 1.6), (0, .3, 5.2, 2.2), (.1, 1.6, 3.6, 1.3)): add(ball(x + a, y + h, z + b, q, rgb(244, 176, 44) * r.uniform(.9, 1.08), 9, 6, q * .8, .10, int(h * 10)), x + a, z + b)
    elif k == G.KING:
        s = 1.35; c = rgb(158, 154, 172); f = prism(x, z, y - .3, y + 1.1 * s, 1.25, 1.2, c * .85, 6) + prism(x, z, y + 1.1 * s, y + 4.9 * s, .98, .84, c, 10, 0, False) + prism(x, z, y + 4.9 * s, y + 5.7 * s, 1.30, .62, c * 1.04, 10) + prism(x, z, y + 5.7 * s, y + 6.9 * s, .52, .50, c * 1.08, 9) + prism(x, z, y + 6.7 * s, y + 7.5 * s, .56, .72, rgb(206, 184, 128), 7); add(f)
        for q in (-1, 1): add(prism(x + q * 1.12, z + .15, y + 2.6 * s, y + 5.2 * s, .34, .42, c * .97, 7), x + q * 1.1, z + .2)
        add(prism(x, z + 1.05, y + 1.0 * s, y + 3.9 * s, .10, .16, rgb(196, 192, 204), 4, .8) + prism(x, z + 1.05, y + 3.5 * s, y + 3.7 * s, .5, .5, rgb(206, 184, 128), 4, 0), x, z + 1.1)
    elif k == G.PIER: add(prism(x, z, y - .3, y + 6.2, 1.02, .88, rgb(170, 164, 178), 6)); add(prism(x, z, y + 6.2, y + 7.0, 1.22, 1.30, rgb(190, 182, 186), 6)); add(prism(x + .9, z, y + 7.0, y + 7.7, .9, .55, rgb(176, 168, 180), 5, .4))
    elif k == G.RUIN:
        q = v % 4; c = rgb(196, 188, 190)
        if q == 0: add(prism(x, z, y, y + 3.6, .80, .74, c, 9)); add(prism(x + .2, z - .1, y + 3.6, y + 4.5, .5, .3, c * .95, 5, .5))
        elif q == 1: add(prism(x, z, y, y + 1.5, .72, .68, c, 4, .78)); add(prism(x - .4, z, y + 1.5, y + 2.3, .34, .3, c, 4, .78))
        elif q == 2: add(prism(x, z, y, y + 2.4, .78, .7, c * .96, 9)); add(prism(x, z, y + 2.4, y + 2.9, .82, .82, c, 6))
        else: add(prism(x - .3, z, y, y + 1.0, .5, .4, c * .9, 5)); add(prism(x + .4, z + .2, y, y + .6, .4, .3, c * .9, 5), x + .4, z + .2)
    elif k == G.CRYSTAL:
        for a, b, h, w in ((-.38, -.22, 1.7, .25), (.36, -.12, 2.3, .30), (.02, .34, 1.4, .24), (.05, -.4, 2.8, .30)): add(prism(x + a, z + b, y, y + h * .72, w * .8, w, rgb(74, 200, 248), 6, a, False, .55) + prism(x + a, z + b, y + h * .72, y + h, w, 0, rgb(150, 238, 255), 6, a, False, .75), x + a, z + b)
    elif k == G.ROCKS: add(ball(x - .2, y + .35, z - .1, .75, rgb(146, 144, 166), 6, 4, .62, .16, v)); add(ball(x + .55, y + .2, z + .45, .42, rgb(160, 156, 176), 6, 3, .36, .16, v + 1), x + .5, z + .5)
    return o
def castle(x, y, z):
    o = []; add = lambda f, a=x, b=z: o.append((a, b, f)); win = lambda a, b, c, q: [quad([(a - q, b, c), (a + q, b, c), (a + q, b + q * 2.4, c), (a, b + q * 3.4, c), (a - q, b + q * 2.4, c)], (0, 0, 1), rgb(255, 206, 104), 1.0)]
    P = [(x + 2.05 * math.cos(k * math.pi / 3), z + 2.05 * math.sin(k * math.pi / 3)) for k in range(6)]
    add(prism(x, z, y, y + 1.75, 2.0, 1.95, STONE * .93, 6)); add(prism(x, z - .2, y + 1.7, y + 4.6, 1.12, 1.06, STONE, 10) + prism(x, z - .2, y + 4.5, y + 4.9, 1.24, 1.24, STONE * 1.03, 10) + prism(x, z - .2, y + 4.9, y + 7.6, 1.26, 0, ROOF, 10, 0, False), x, z - .3)
    add(win(x, y + 3.2, z + .92, .15) + win(x - .5, y + 2.5, z + .86, .11) + win(x + .5, y + 2.5, z + .86, .11), x, z + .8)
    for a, b, h in ((-.95, .55, 3.1), (.95, .55, 3.1), (-1.0, -.7, 3.7), (1.0, -.7, 3.7)): add(prism(x + a, z + b, y + 1.6, y + h, .44, .42, STONE, 8) + prism(x + a, z + b, y + h, y + h + 1.5, .54, 0, ROOF * 1.06, 8, 0, False) + (win(x + a, y + h - .75, z + b + .43, .08) if b > 0 else []), x + a, z + b)
    for a, b in P: add(prism(a, b, y - .1, y + 2.6, .58, .52, STONE, 9) + prism(a, b, y + 2.5, y + 2.75, .62, .62, STONE * 1.03, 9) + prism(a, b, y + 2.75, y + 4.6, .68, 0, ROOF, 9, 0, False) + (win(a, y + 1.4, b + .56, .10) if b > z - .1 else []), a, b)
    add(win(x, y + .02, z + 1.76, .30) + win(x - .72, y + .8, z + 1.75, .10) + win(x + .72, y + .8, z + 1.75, .10), x, z + 2.2); return o
def portal(x, y, z):
    o = []; o.append((x, z, prism(x, z, y - .1, y + .25, 1.0, .95, DARK * 1.3, 6)))
    for q in (-1, 1): o.append((x + q * .8, z, prism(x + q * .82, z, y, y + 2.7, .30, .24, DARK, 6) + prism(x + q * .82, z, y + 2.7, y + 3.7, .24, 0, DARK * 1.4, 6, 0, False)))
    n = 14; c = [(x + .74 * math.cos(2 * math.pi * k / n), y + 1.45 + 1.15 * math.sin(2 * math.pi * k / n), z + .05) for k in range(n)]; d = [(x + .40 * math.cos(2 * math.pi * k / n), y + 1.45 + .62 * math.sin(2 * math.pi * k / n), z + .09) for k in range(n)]; o.append((x, z + .1, [quad(c, (0, 0, 1), rgb(236, 52, 26), 1.0), quad(d, (0, 0, 1), rgb(255, 178, 84), 1.0)])); o.append((x, z + .02, prism(x, z, y + 2.55, y + 2.95, 1.0, .85, DARK * 1.2, 6, 0, True, 0, 1.0))); return o
def tower(x, y, z, n):
    q, h = {1: (.60, 2.1), 3: (1.05, 3.2), 7: (1.75, 4.4)}[n]; f = prism(x, z, y, y + h * .16, q * 1.12, q * 1.06, STONE * .86, 10) + prism(x, z, y + h * .16, y + h, q, q * .86, STONE, 10) + prism(x, z, y + h, y + h * 1.12, q * 1.12, q * 1.12, STONE * 1.02, 10) + prism(x, z, y + h * 1.12, y + h * 1.12 + q * 1.8, q * 1.10, 0, ROOF, 10, 0, False)
    w = q * .16; return [(x, z, f + [quad([(x - w, y + h * .6, z + q * .95), (x + w, y + h * .6, z + q * .95), (x + w, y + h * .6 + w * 3, z + q * .95), (x - w, y + h * .6 + w * 3, z + q * .95)], (0, 0, 1), rgb(255, 206, 104), 1.0)])]
def mountain(x, y, z, h, r, seed):          # low-poly peak with ribs; the snow line is drawn later
    q = np.random.default_rng(seed); n, m = 18, 7; an = np.arange(n) * 2 * math.pi / n; rib = .80 + .34 * (np.arange(n) % 2) * q.uniform(.6, 1.2, n) + q.uniform(-.08, .08, n); t = np.linspace(0, 1, m + 1); P = np.zeros((m + 1, n, 3)); lx, lz = q.uniform(-.12, .12, 2) * r
    for i, u in enumerate(t):
        w = 1 - u; rr = r * rib * w * (1 + .16 * q.uniform(-1, 1, n) * (i > 0)); P[i] = np.stack([x + lx * u + rr * np.cos(an), y + h * (1 - w ** 1.0 * (1 - .16 * math.sin(math.pi * u))) + (h * .035 * q.uniform(-1, 1, n) if 0 < i < m else np.zeros(n)), z + lz * u + rr * np.sin(an)], 1)
    o = []; c = rgb(166, 132, 136)
    for i in range(m):
        for k in range(n):
            a, b, d, e = P[i, k], P[i, (k + 1) % n], P[i + 1, (k + 1) % n], P[i + 1, k]
            for tr in ((a, b, d), (a, d, e)) if i < m - 1 else ((a, b, e),):
                v = np.cross(tr[2] - tr[0], tr[1] - tr[0]); l = np.linalg.norm(v)
                if l > 1e-6: o.append((list(tr), v / l, c, -(y + h * .30)))          # negative glow: height of the snow line
    return o

def render(st, eye, at, fov, name=None, size=(1600, 900), light="dusk", ss=1.5, sunaz=None, back=None, glow=1.0, lift=0.0):
    T0 = time.time(); li = LIGHTS[light]; W, Hh = int(size[0] * ss), int(size[1] * ss); E = np.array(eye, float); f = np.array(at, float) - E; f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); Kp = Hh / 2 / math.tan(math.radians(fov / 2))
    def P(p): q = np.asarray(p, float) - E; a = np.maximum(q @ f, .4); return np.stack([W / 2 + Kp * (q @ r) / a, Hh / 2 - Kp * (q @ u) / a], -1)
    sh = li.get("az"); sh = np.array(sunaz if sunaz is not None else sh if sh is not None else (0, -1), float); sh /= np.linalg.norm(sh); el = li["el"]; sun = np.array((sh[0] * math.cos(el), math.sin(el), sh[1] * math.cos(el)))
    cat = lambda k: np.concatenate([g[k] for g in st.g]); X, Y, Z, lev, kind, nb, wet, nwet, deep, mist = [cat(k) for k in ("x", "y", "z", "lev", "kind", "nb", "wet", "nwet", "deep", "mist")]; look = np.array(G.LOOKS)[np.clip(lev, 0, 16)]
    # ---- faces: number -> normal, point, what it is
    FN, FP, FM, FC, FK, FG = [(0, 1, 0)], [(0, 0, 0)], [0], [0], [(0, 0, 0)], [0.0]          # normal, point, material, column, colour, glow
    img = Image.new("I", (W, Hh), 0); d = ImageDraw.Draw(img); D = np.hypot(X - E[0], Z - E[2]); c = np.stack([X, Y, Z], 1); a = (c - E) @ f; deepness = a; s = P(c); mg = 170 * ss; low = P(np.stack([X, np.maximum(nb.min(1), Y - 14), Z], 1)); inn = lambda s: (s[:, 0] > -mg) & (s[:, 0] < W + mg) & (s[:, 1] > -mg) & (s[:, 1] < Hh + mg); vis = np.flatnonzero((a > .8) & (inn(s) | inn(low) | inn((s + low) / 2))); vis = vis[np.argsort(-D[vis])]
    cx, cz = np.array([k[0] for k in CO]) * 1.002, np.array([k[1] for k in CO]) * 1.002; PT = P(np.stack([X[vis][:, None] + cx, np.repeat(Y[vis][:, None], 6, 1), Z[vis][:, None] + cz], -1)); see = NOR[:, 0] * (E[0] - X[vis][:, None] - NOR[:, 0] * AP) + NOR[:, 1] * (E[2] - Z[vis][:, None] - NOR[:, 1] * AP) > 0; tall = nb[vis] < Y[vis][:, None] - .04; PB = P(np.stack([np.repeat(X[vis][:, None] + cx, 6, 0).reshape(-1, 6, 6), np.repeat(nb[vis][:, :, None], 6, 2) - .02, np.repeat(Z[vis][:, None] + cz, 6, 0).reshape(-1, 6, 6)], -1))
    def face(poly, n, p, mat, col, cc=(0, 0, 0), g=0.0): FN.append(n); FP.append(p); FM.append(mat); FC.append(col); FK.append(cc); FG.append(g); d.polygon(poly, fill=len(FN) - 1)
    def thing(parts, col):
        for a, b, fs in sorted(parts, key=lambda q: -((q[0] - E[0]) ** 2 + (q[1] - E[2]) ** 2)):
            for pts, n, cc, g in sorted((q for q in fs if n_ok(q)), key=lambda q: -sum((np.mean(q[0], 0) - E) ** 2)): face([tuple(t) for t in P(np.array(pts))], n, pts[0], HILL if g < 0 else GLOW if g > 0 else THING, col, cc, -g if g < 0 else g)
    n_ok = lambda q: float(np.dot(q[1], E - q[0][0])) > 0 or q[3] == 1.0
    grp = np.concatenate([np.full(len(g["ids"]), i) for i, g in enumerate(st.g)]); cid = np.concatenate([g["ids"] for g in st.g]); ways = {}
    for i, g in enumerate(st.g):          # which sides of a hexagon the road crosses
        for p in g["roads"]:
            for k, v in enumerate(p):
                q = ways.setdefault((i, v), set())
                for w in p[max(0, k - 1):k] + p[k + 1:k + 2]: j = np.flatnonzero(NB[v] == w); len(j) and q.add(int(j[0]))
    late = {}
    for i, g in enumerate(st.g):          # a castle is drawn with its southern hexagon, so nothing of its own ground covers it
        cs = getattr(g["run"], "castle", None)
        if cs is not None and g["col"][cs] >= 0: k = int(g["col"][NB[cs][3]]); late[k] = late.get(k, []) + castle(FX[cs] + g["off"][0], g["y"][g["col"][cs] - g["first"]], FZ[cs] + g["off"][2])
        for v, n in g["towers"].items():
            k = int(g["col"][v]);
            if k >= 0: j = {1: v, 3: int(NB[v][2]), 7: int(NB[v][3])}[n]; q = 0 if n != 3 else 1; mx, mz = (FX[v], FZ[v]) if not q else np.mean([(FX[w], FZ[w]) for w in (v, NB[v][1], NB[v][2])], 0); j = int(g["col"][j]); late[j] = late.get(j, []) + tower(mx + g["off"][0], g["y"][k - g["first"]], mz + g["off"][2], n)
    solid = []          # what throws a shadow besides the land: x, z, radius, top
    for i, k in enumerate(vis.tolist()):
        x, y, z = float(X[k]), float(Y[k]), float(Z[k]); T = [tuple(q) for q in PT[i]]; g = st.g[grp[k]]; v = int(cid[k]); far = D[k]
        for q in np.flatnonzero(see[i] & tall[i]).tolist(): a1, b1 = FACE[q]; n = NOR[q]; o = .8 if T[a1][0] < T[b1][0] else -.8; face([(T[a1][0] - o, T[a1][1]), (T[b1][0] + o, T[b1][1]), (PB[i, q, b1, 0] + o, PB[i, q, b1, 1]), (PB[i, q, a1, 0] - o, PB[i, q, a1, 1])], (n[0], 0, n[1]), (x + n[0] * AP, y, z + n[1] * AP), SIDE, k, (q, nb[k, q], 0))
        if E[1] > y: face(T, (0, 1, 0), (x, y, z), WATER if wet[k] else TOP, k)
        w = ways.get((grp[k], v))
        if w and far < 260:
            if wet[k]:
                for e in w:
                    for t in (.28, .62): xx, zz = x + NOR[e][0] * AP * t * 1.3 + .1 * math.sin(k), z + NOR[e][1] * AP * t * 1.3; thing([(xx, zz, prism(xx, zz, y - .1, y + .12, .24, .20, rgb(206, 196, 190), 6))], k)
            else:
                e = sorted(w); a = NOR[e[0]] * AP; b = NOR[e[1]] * AP if len(e) > 1 else a * 0; t = np.linspace(0, 1, 7)[:, None]; m = a * (1 - t) ** 2 + b * t ** 2 if len(e) > 1 else a * (1 - t); dd = np.gradient(m, axis=0); dd /= np.linalg.norm(dd, axis=1)[:, None] + 1e-6; nn = np.stack([-dd[:, 1], dd[:, 0]], 1)
                for ww, cc in ((.50, (.55, .46, .36)), (.40, (.92, .84, .70))): q = np.concatenate([m + nn * ww, (m - nn * ww)[::-1]]); face([tuple(p) for p in P(np.stack([x + q[:, 0], np.full(len(q), y), z + q[:, 1]], 1))], (0, 1, 0), (x, y, z), ROAD, k, cc)
                for e3 in e[2:]: b = NOR[e3] * AP; m = b * np.linspace(1, 0, 5)[:, None]; nn = np.array((-b[1], b[0])) / AP * .36; q = np.concatenate([m + nn, (m - nn)[::-1]]); face([tuple(p) for p in P(np.stack([x + q[:, 0], np.full(len(q), y), z + q[:, 1]], 1))], (0, 1, 0), (x, y, z), ROAD, k, (.92, .84, .70))
        kd = int(kind[k]); dice = (v * 7919) % 1009 / 1009
        if kd == 0 and not w and not wet[k] and v not in g["towers"] and k not in late and far < 200 and light != "studio" and not any(int(q) in g["gates"] for q in (v, *NB[v])):
            if look[k] == 1 and dice < .10 or look[k] == 3 and dice < .05: thing(things(G.FOREST, x, y, z, v, far, 0)[:1 + (dice < .04)], k)
            elif look[k] in (3, 4) and dice > .955: thing([(a, b, f) for a, b, f in things(G.ROCKS, x, y, z, v, far, 0)], k)
        if (kd == G.FIELD or look[k] == 2 and not wet[k] and kd == 0) and far < 75 and light != "studio":          # tall golden grass
            q = np.random.default_rng(v); m = 30 if far < 52 else 16
            for xx, zz, h in sorted(zip(q.uniform(-.75, .75, m), q.uniform(-.72, .72, m), q.uniform(.25, .52, m)), key=lambda t: t[1]):
                if abs(xx) * .9 + abs(zz) * .55 < .82: face([tuple(p) for p in P([(x + xx - .07, y, z + zz), (x + xx + .07, y, z + zz), (x + xx + .10, y + h, z + zz), (x + xx - .05, y + h * .9, z + zz)])], (0, .8, .6), (x, y, z + zz), BLADE, k, tuple(rgb(238, 190, 66) * q.uniform(.86, 1.1)))
        if kd in (G.FOREST, G.OAK, G.KING, G.PIER, G.RUIN, G.CRYSTAL, G.ROCKS) and v not in g["towers"]: thing(things(kd, x, y, z, v, far, 0), k); solid.append((x, z, {G.OAK: 3.2, G.KING: 1.2}.get(kd, .85), y + {G.FOREST: 1.9, G.OAK: 6.2, G.KING: 9, G.PIER: 7, G.RUIN: 2.4, G.CRYSTAL: 1.4, G.ROCKS: .8}[kd]))
        if v in g["gates"]: thing(portal(x, y, z), k)
        if v in g["peaks"]: h, rr, sd = g["peaks"][v]; thing([(x, z, mountain(x, y - 1.5, z, h, rr, sd))], k)
        if k in late: thing(late[k], k)
    for g in st.g:
        cs = getattr(g["run"], "castle", None)
        if cs is not None and g["col"][cs] >= 0: solid.append((FX[cs] + g["off"][0], FZ[cs] + g["off"][2], 1.9, g["y"][g["col"][cs] - g["first"]] + 4.4))
        for v, n in g["towers"].items():
            if g["col"][v] >= 0: solid.append((FX[v] + g["off"][0], FZ[v] + g["off"][2], {1: .6, 3: 1.0, 7: 1.6}[n], g["y"][g["col"][v] - g["first"]] + {1: 2.8, 3: 4.4, 7: 6.4}[n]))
    T1 = time.time()
    # ---- the land as a fine sheet of heights: for shadow, sky light and shores
    q = vis[D[vis] < 330]; RS = .25; x0, x1, z0, z1 = X[q].min() - 2, X[q].max() + 2, Z[q].min() - 2, Z[q].max() + 2; gx, gz = np.arange(x0, x1, RS), np.arange(z0, z1, RS); mx, mz = np.meshgrid(gx, gz); HF = np.full(mx.shape, -6., f32); WM = np.zeros(mx.shape, f32); DM = WM.copy()
    for g in st.g:
        gx0, gx1, gz0, gz1 = g["x"].min() - 1.2, g["x"].max() + 1.2, g["z"].min() - 1.2, g["z"].max() + 1.2; i0, i1 = np.searchsorted(gx, (gx0, gx1)); j0, j1 = np.searchsorted(gz, (gz0, gz1))
        if i1 <= i0 or j1 <= j0: continue
        k = g["col"][G.cells(mx[j0:j1, i0:i1] - g["off"][0], mz[j0:j1, i0:i1] - g["off"][2])]; on = k >= 0; HF[j0:j1, i0:i1][on] = np.maximum(HF[j0:j1, i0:i1][on], Y[k[on]]); WM[j0:j1, i0:i1][on] = wet[k[on]]; DM[j0:j1, i0:i1][on] = deep[k[on]]
    bare = HF.copy()
    for x, z, rr, h in solid:
        i, j, m = int((x - x0) / RS), int((z - z0) / RS), int(rr / RS) + 1; a, b, c2, d2 = max(0, j - m), j + m + 1, max(0, i - m), i + m + 1; w = HF[a:b, c2:d2]
        if w.size: on = np.hypot(mx[a:b, c2:d2] - x, mz[a:b, c2:d2] - z) < rr; w[on] = np.maximum(w[on], h - (rr < .9) * .9 * np.hypot(mx[a:b, c2:d2] - x, mz[a:b, c2:d2] - z)[on])
    def blur(a, m):
        for ax in (0, 1):
            for _ in range(2): p = np.pad(a, [(m + 1, m) if i == ax else (0, 0) for i in (0, 1)], mode="edge"); cs = np.cumsum(p, ax, dtype=np.float64); a = ((cs[2 * m + 1:] - cs[:-2 * m - 1]) if ax == 0 else (cs[:, 2 * m + 1:] - cs[:, :-2 * m - 1])) / (2 * m + 1)
        return a.astype(f32)
    B1, B2, WB, DB = blur(bare, 7), blur(bare, 20), blur(WM, 3), blur(DM, 4)
    # ---- every picture point
    I = np.array(img); hole = (I == 0) & (((Hh / 2 - np.arange(Hh)) / Kp * u[1] + f[1]) < -.02)[:, None]          # hair cracks between faces: take the neighbour
    for sx, sy in ((1, 0), (-1, 0), (2, 0), (-2, 0), (0, 1), (0, -1), (3, 0), (-3, 0)): v = np.roll(np.roll(I, sx, 1), sy, 0); v[[0, -1]] = 0; v[:, :3] = 0; v[:, -3:] = 0; I = np.where(hole & (I == 0), v, I)
    I = I.ravel(); N, PP, M, C, KC, GL = np.array(FN, f32), np.array(FP, np.float64), np.array(FM, np.int8), np.array(FC, np.int32), np.array(FK, f32), np.array(FG, f32); px, py = np.meshgrid((np.arange(W) + .5 - W / 2) / Kp, (Hh / 2 - np.arange(Hh) - .5) / Kp); px, py = px.ravel().astype(f32), py.ravel().astype(f32)
    ray = [(f[i] + px * r[i] + py * u[i]).astype(f32) for i in range(3)]; nl = np.sqrt(ray[0] ** 2 + ray[1] ** 2 + ray[2] ** 2); hz = np.hypot(ray[0], ray[2]); tosun = (ray[0] * sh[0] + ray[2] * sh[1]) / np.maximum(hz, 1e-4); elev = ray[1] / np.maximum(hz, 1e-4); az = np.arctan2(ray[0] * -sh[1] + ray[2] * sh[0], np.clip(ray[0] * sh[0] + ray[2] * sh[1], -9, 9)); fg0, fg1 = li["fog"]; w = np.clip(tosun, 0, 1) ** 10; FOG = fg1 + (fg0 - fg1) * w[:, None]; OUTC = np.zeros((W * Hh, 3), f32)
    # the sky, for every point: land far away melts into the sky that stands behind it
    k = np.arange(W * Hh)
    if back is not None: OUTC[k] = back(px[k] * Kp / W * 2, py[k] * Kp / Hh * 2)
    elif light == "dusk":
        e = elev[k]; w1 = np.clip(tosun[k], 0, 1) ** 5; g1, g2, g3, g4 = rgb(255, 230, 168), rgb(255, 211, 170), rgb(242, 184, 182), rgb(190, 160, 204); t = np.clip(e / .62, 0, 1)[:, None]; col = np.where(t < .28, g1 + (g2 - g1) * t / .28, np.where(t < .6, g2 + (g3 - g2) * (t - .28) / .32, g3 + (g4 - g3) * (t - .6) / .4)); low = np.clip(1 - e / .10, 0, 1)[:, None]; col = col * (1 - low) + FOG[k] * low; col = col + (g1 - col) * (.55 * w1 * np.clip(1 - e * 2.2, 0, 1))[:, None]
        cl = noise(az[k] * 9, e * 60, 26, 0) + .5 * noise(az[k] * 30, e * 160, 26, 2); cl = smooth((cl - .55) / 1.3) * smooth(e / .08) * .62; col = col + (rgb(255, 208, 176) * (1 - .25 * (1 - w1[:, None])) - col) * cl[:, None]
        for lay, (hh, cc, sn, seed, fr) in enumerate(((.150, rgb(214, 158, 174), rgb(255, 214, 190), 3.1, 1.0), (.115, rgb(176, 128, 164), rgb(246, 200, 196), 7.7, 1.35))):          # mountains on the horizon, open where the sun stands
            q = np.random.default_rng(int(seed * 10)); top = np.zeros(len(k), f32)
            for c0 in np.arange(-1.5, 1.5, .13 * fr): c0 += q.uniform(-.04, .04); hh_ = hh * smooth((abs(c0) - .10) / .50) * q.uniform(.55, 1.25); ww = hh_ * q.uniform(1.5, 2.1) + .01; dd = az[k] - c0; top = np.maximum(top, hh_ * (1 - np.abs(dd + .012 * np.sin(dd * 90 + c0 * 50)) / ww))
            on = (e < top) & (top > .004); snow = smooth((e - top * .56 - .012 * noise(az[k] * 16 + seed, e * 0 + seed, 9, 0)) / .005); lit = 1 + .06 * np.clip(noise(az[k] * 22, e * 14, 9, 0), -1, 1); cc = (cc * (1 - snow[:, None]) + sn * snow[:, None]) * lit[:, None]; hzf = np.clip(1 - e / np.maximum(top, .02), 0, 1)[:, None] ** 1.2; cc = cc * (1 - hzf) + FOG[k] * hzf; al = (on * smooth((e + .004) / .02))[:, None]; col = col * (1 - al) + cc * al
        an = np.arccos(np.clip((ray[0][k] * sh[0] + ray[2][k] * sh[1]) * math.cos(.085) / nl[k] + ray[1][k] / nl[k] * math.sin(.085), -1, 1)); col = col + (V(1.0, .97, .84) - col) * smooth((.056 - an) / .008)[:, None]; col = col + V(1.0, .80, .46) * (.45 * np.exp(-an * 7.5) + .5 * np.exp(-an * 24))[:, None]
        OUTC[k] = col
    else: OUTC[k] = FOG[k]
    # the land
    k = np.flatnonzero(I > 0); fi = I[k]; m = M[fi]; co = C[fi]; n = N[fi]; rx, ry, rz = ray[0][k], ray[1][k], ray[2][k]; dn = rx * n[:, 0] + ry * n[:, 1] + rz * n[:, 2]; q = ((PP - E) * N).sum(1).astype(f32)[fi]; t = q / np.where(np.abs(dn) < 1e-5, 1e-5, dn); sm = (m == SIDE) & (np.abs(dn) < .12 * nl[k]); t = np.where(sm, (np.hypot(PP[:, 0] - E[0], PP[:, 2] - E[2]).astype(f32)[fi]) / np.maximum(hz[k], 1e-3), t); tc = deepness[co].astype(f32); rg = np.where(m == HILL, 24, np.where((m == THING) | (m == GLOW), 4.5, 1.25)).astype(f32); t = np.clip(np.clip(t, tc - rg, tc + rg), .3, 900); x, y, z = (E[0] + rx * t).astype(f32), (E[1] + ry * t).astype(f32), (E[2] + rz * t).astype(f32); dist = np.hypot(x - E[0], z - E[2]); det = np.clip(1.25 - dist / 95, .0, 1)          # small detail fades with distance
    lx, lz = x - X[co].astype(f32), z - Z[co].astype(f32); lk = look[co]; kd = kind[co]; n1, n2 = noise(x, z, 46, 0), noise(x, z, 9, 2); A = np.zeros((len(k), 3), f32); ao = np.ones(len(k), f32); hs = ((cid[co] * 7919) % 101 / 50.5 - 1).astype(f32); emi = np.zeros((len(k), 3), f32)
    top = (m == TOP) | (m == ROAD) | (m == WATER); edge = np.full(len(k), 9., f32); shore = np.full(len(k), 9., f32); rim = np.zeros(len(k), f32)
    for j in range(6):
        i = np.flatnonzero(top); dd = AP - lx[i] * NOR[j, 0] - lz[i] * NOR[j, 1]; dh = (nb[:, j] - Y).astype(f32)[co[i]]; edge[i] = np.minimum(edge[i], dd); hi = dh > .1; ao[i] *= 1 - np.where(hi & (m[i] != WATER), .42 * np.exp(-dd * 2.6) * np.minimum(1, dh / 1.4), 0); rim[i] = np.maximum(rim[i], np.where(dh < -.3, np.exp(-dd * 9), 0)); land = ~nwet[:, j][co[i]] & (m[i] == WATER) & (dh > -.1); shore[i] = np.where(land, np.minimum(shore[i], dd), shore[i])
    ir, jr = np.clip(((x - x0) / RS).astype(np.int32), 0, HF.shape[1] - 1), np.clip(((z - z0) / RS).astype(np.int32), 0, HF.shape[0] - 1)
    # turf, gold, rock, crag, snow
    i = np.flatnonzero(m == TOP); a = TOPS[np.where(kd[i] == G.TURF, 1, lk[i])]; g = lk[i]; tf = kd[i] == G.TURF; var = 1 + .040 * hs[i] + np.where(g > 2, .025, .045) * n1[i] + np.where(g > 2, .022, .05) * n2[i] * det[i]; wm = np.where(g > 2, .012, .045) * n1[i]; warm = np.stack([1 + wm, np.ones(len(i), f32), 1 - 1.6 * wm], 1); a = a * var[:, None] * warm; a[kd[i] == G.CASTLE] = rgb(206, 196, 184) * (1 + .05 * n2[i][kd[i] == G.CASTLE])[:, None]; a[kd[i] == G.FIELD] = rgb(232, 194, 78) * (1 + .07 * np.sin(lx[i][kd[i] == G.FIELD] * 14))[:, None]; ice = kd[i] == G.ICE; a[ice] = rgb(158, 220, 240) * (1 + .10 * n2[i][ice] + .05 * n1[i][ice])[:, None]
    gr = np.isin(g, (0, 1)) | tf; fl = gr & (noise(x[i], z[i], 5, 1) > 2.45) & (det[i] > .45); a[fl] = a[fl] * .5 + rgb(250, 246, 214) * .5; st2 = np.isin(g, (3, 4)) & ~tf & ~ice; ck = np.abs(noise(x[i], z[i], 15, 0)); a = a * np.where(st2, 1 - .30 * np.exp(-ck * 22) * det[i], 1)[:, None]; mo = np.where((g == 4) & st2, smooth((noise(x[i], z[i], 21, 2) - .9) / .8) * .5, 0)[:, None]; a = a * (1 - mo) + rgb(120, 142, 96) * mo
    a = a * (1 - (.17 * np.exp(-(edge[i] / .045) ** 2) * det[i] * np.where(g == 5, .35, 1)))[:, None] * (1 + .20 * rim[i] * np.where(gr, 1, .6))[:, None]; A[i] = a
    i = np.flatnonzero(m == ROAD); a = KC[fi[i]] * (1 + .06 * n2[i] + .05 * hs[i])[:, None]; cob = noise(x[i], z[i], 6.5, 1); A[i] = a * (1 - .22 * (cob < -.7) * det[i])[:, None]
    # walls: grass or snow hangs over the top, earth in layers below green land, blocks of stone in the high ridges
    i = np.flatnonzero(m == SIDE); sd = KC[fi[i], 0].astype(int); foot = KC[fi[i], 1]; ty = Y[co[i]].astype(f32); uu = -lx[i] * NOR[sd, 1] + lz[i] * NOR[sd, 0] + co[i] % 97 * 1.7; dt = ty - y[i]; g = lk[i]; oy = np.concatenate([np.full(len(q["ids"]), q["off"][1]) for q in st.g]).astype(f32)[co[i]]; yy = y[i] - oy; wv = noise(uu, yy, 13, 0); wf = noise(uu, yy, 4.5, 2)
    lay = np.sin((yy + .07 * wv) * 2 * math.pi / .7 * 1.0) + .6 * np.sin((yy + .05 * wf) * 2 * math.pi / .235); earth = rgb(122, 80, 58) * (1 + .15 * lay * (.35 + .65 * det[i]) + .07 * wf)[:, None]; ry_ = yy / .35 + .02 * wv; row = np.floor(ry_); hb = np.sin(row * 12.9898 + co[i] * .37) * 43.7; bx = uu / .52 + (hb - np.floor(hb)); bl = np.floor(bx); hv = np.sin(bl * 78.2 + row * 37.7) * 43.7; hv = hv - np.floor(hv); mort = np.minimum(np.minimum(ry_ - row, 1 - ry_ + row) * .35, np.minimum(bx - bl, 1 - bx + bl) * .52); stone = rgb(150, 150, 178) * (1 + (.15 * (hv - .5) + .06 * wf - .30 * np.exp(-(mort / .028) ** 2)) * (.25 + .75 * det[i]) - .10 * (row % 2 == 0))[:, None]
    isst = (yy > 2.5 + .10 * wv) & (g >= 3) | (g >= 4) & (yy > .75 + .1 * wv) & (g != 9); ex = np.isin(kd[i], (G.KING, G.PIER)); a = np.where((isst | ex)[:, None], stone, earth); lip = np.where(g == 5, .20 + .20 * np.abs(noise(uu, uu * 0 + 3, 3.1, 2)), np.where(g < 3, .13 + .07 * np.abs(noise(uu, uu * 0 + 9, 2.7, 1)), .07)); tfs = kd[i] == G.TURF; lip = np.where(tfs, .16 + .06 * np.abs(wf), lip); tc = TOPS[np.where(tfs, 1, g)]; on = (dt < lip) & ~wet[co[i]]; a = np.where(on[:, None], tc * np.where(g == 5, .97, .80)[:, None], a); a = a * (1 - .22 * np.exp(-((dt - lip) / .06) ** 2) * (dt > lip))[:, None]
    ic = kd[i] == G.ICE; a[ic] = (rgb(140, 214, 240) * (1 + .12 * wf + .10 * np.sin(uu * 9 + wv))[:, None])[ic]; fa = wet[co[i]] & (kd[i] > 0); a[fa] = (rgb(196, 230, 248) * (1 + .16 * noise(uu, yy * .12, 3.2, 1))[:, None])[fa]; emi[i[fa]] = .22 * a[fa]; a[wet[co[i]] & ~fa] = rgb(70, 150, 205)
    ao[i] *= (.66 + .34 * smooth((y[i] - foot) / 1.5)) * (1 - .10 * np.exp(-np.maximum(0, .5 - np.abs(-lx[i] * NOR[sd, 1] + lz[i] * NOR[sd, 0])) * 14)); A[i] = a
    i = np.flatnonzero((m == THING) | (m == GLOW) | (m == BLADE)); A[i] = KC[fi[i]] * (1 + .05 * n2[i])[:, None]; j = i[m[i] == GLOW]; emi[j] = KC[fi[j]] * GL[fi[j]][:, None] * 1.05; i = np.flatnonzero(m == BLADE); ao[i] *= .62 + .38 * smooth((y[i] - Y[co[i]]) / .3)
    i = np.flatnonzero(m == HILL); sl = GL[fi[i]]; w = smooth((y[i] - sl + 1.9 * noise(x[i] + z[i], y[i] * .30, 60, 0) + 1.0 * noise(x[i] - z[i], y[i] * .3, 30, 0) + 9 * (n[i, 1] - .46)) / .9)[:, None]; A[i] = KC[fi[i]] * (1 - w) + rgb(255, 240, 244) * 1.12 * w
    # shadow and sky light
    sx, sz, ty = sh[0], sh[1], math.tan(el); lit = np.ones(len(k), f32); hx, hy, hz2 = x + n[:, 0] * .30, y + n[:, 1] * .04, z + n[:, 2] * .30; act = np.flatnonzero((m != GLOW) & (dist < 330)); xx, yy, zz = hx[act], hy[act], hz2[act]; l = np.ones(len(act), f32); q = .40 + (.10 if light == "day" else .30) * np.random.default_rng(1).random(len(act)).astype(f32)
    while q.max() < 46: ii = ((xx + sx * q - x0) / RS).astype(np.int32); jj = ((zz + sz * q - z0) / RS).astype(np.int32); on = (ii >= 0) & (jj >= 0) & (ii < HF.shape[1]) & (jj < HF.shape[0]); o = np.where(on, HF[np.clip(jj, 0, HF.shape[0] - 1), np.clip(ii, 0, HF.shape[1] - 1)], -9) - yy - ty * q; l = np.minimum(l, np.clip(.5 - o / (.16 + .11 * q), 0, 1)); q += .26 + q * .046
    lit[act] = l; vf = np.where(m == HILL, .25, 1); ao *= (1 - .55 * np.clip((B1[jr, ir] - y - .1) * .16, 0, .75) * vf) * (1 - .50 * np.clip((B2[jr, ir] - y) * .085, 0, .8) * vf); ndl = np.clip(n[:, 0] * sun[0] + n[:, 1] * sun[1] + n[:, 2] * sun[2], 0, 1); ndl = np.where((m == THING) | (m == BLADE), .25 + .75 * ndl, ndl); sky = li["sky"]; up = np.where(m == HILL, 1.12, .80 + .20 * n[:, 1]); bounce = V(.10, .085, .05) * np.clip(1 - np.abs(n[:, 1]), 0, 1)[:, None] * np.clip(1.2 - (y - B2[jr, ir]) * .1, .2, 1.2)[:, None]
    ndl = ndl * np.where(m == SIDE, smooth(np.abs(dn) / nl[k] / .10), 1); face_ = np.clip(-(n[:, 0] * sun[0] + n[:, 2] * sun[2]), 0, 1); amb = sky * (ao * up * (1 - .10 * face_))[:, None] + bounce * ao[:, None]; col = A * (amb + li["sun"] * (ndl * lit)[:, None]) + emi
    if light == "dusk": rimg = np.clip(tosun[k], 0, 1) ** 3 * rim * lit * (m == TOP) * .30; col += rimg[:, None] * V(1, .78, .42) * A
    # water
    i = np.flatnonzero(m == WATER)
    if len(i):
        dp = np.clip(DB[jr[i], ir[i]] * 1.35, 0, 1); w1, w2 = noise(x[i], z[i], 17, 2), noise(x[i] + 5, z[i] * .8, 7, 2); base = rgb(84, 186, 206) * (1 - dp[:, None]) + rgb(24, 82, 186) * dp[:, None]; base = base * (1 + .05 * w1 + .04 * w2 * det[i])[:, None]; c1 = base * (sky * (.80 * ao[i])[:, None] + li["sun"] * (.30 * lit[i] + .06)[:, None]) * 1.12
        nx, nz = (.016 * w1 + .012 * w2) * (.5 + .5 * det[i]), .016 * noise(x[i] + 31, z[i], 11, 2); rl = nl[k[i]]; vx, vy, vz = rx[i] / rl, ry[i] / rl, rz[i] / rl; dt = vx * nx + vy + vz * nz; ox, oy, oz = vx - 2 * dt * nx, vy - 2 * dt, vz - 2 * dt * nz; ref = np.clip(ox * sun[0] + oy * sun[1] + oz * sun[2], 0, 1); fr = .04 + .80 * (1 - np.clip(-vy, 0, 1)) ** 5.0; rc = (rgb(255, 214, 160) * np.clip(tosun[k[i]], 0, 1)[:, None] ** 4 + rgb(210, 178, 200) * (1 - np.clip(tosun[k[i]], 0, 1)[:, None] ** 4)) if light == "dusk" else rgb(206, 222, 240); c1 = c1 * (1 - fr[:, None]) + rc * (fr * (.45 + .55 * lit[i]))[:, None]; c1 += V(1., .86, .56) * ((.75 * ref ** 120 + .16 * ref ** 18) * lit[i] * (1 if light == "dusk" else .5))[:, None]
        fo = np.exp(-((shore[i] - .13 - .05 * w2) / .055) ** 2) * .85 + .35 * np.exp(-((shore[i] - .36 - .08 * w1) / .035) ** 2); fo = np.clip(fo, 0, 1) * (.4 + .6 * det[i]); c1 = c1 * (1 - .75 * fo[:, None]) + (rgb(250, 250, 255) * (sky * .9 + li["sun"] * .28 * lit[i][:, None])) * .75 * fo[:, None]; gl = (noise(x[i] * .5, z[i] * 1.6, 8, 1) > 2.35) & (det[i] > .3); c1[gl] += .22; fl = kd[i] == G.FALL; c1[fl] = c1[fl] * .4 + rgb(236, 246, 255) * .55; col[i] = c1
    # mist
    ms = mist[co]; fog = 1 - np.exp(-(np.maximum(0, dist - 40) / li["reach"]) ** li["power"]); low = np.clip(1 - (y + 1) / 13, 0, 1); ms = np.clip(np.maximum(ms * (.80 + .45 * low), smooth((ms - .72) / .24)), 0, 1); ms = np.where(m == HILL, np.clip(ms * .55 + .25 * (1 - smooth((y - 8) / 12)), 0, .8), ms); fog = 1 - (1 - fog) * (1 - ms); fog = np.where(m == GLOW, fog * .35, fog)[:, None]; sk = smooth(elev[k] / .05)[:, None]; OUTC[k] = col * (1 - fog) + (FOG[k] * (1 - sk) + OUTC[k] * sk) * fog
    im = OUTC.reshape(Hh, W, 3); T2 = time.time()
    if light == "dusk" and back is None:          # the sun shines into the picture
        p = P(E + np.array((sh[0], .085, sh[1])) * 500); q = np.hypot(px * Kp + W / 2 - p[0], (Hh / 2 - py * Kp - p[1]) * 1.25).reshape(Hh, W) / W; im = im + V(1.0, .62, .24) * (glow * (.17 * np.exp(-q * 5.5) + .20 * np.exp(-q * 15)))[..., None]
    im = im * (1 + lift); im = np.maximum(im, 0); mx = im.max(-1, keepdims=True); im = im * (np.where(mx > .82, .82 + .18 * (1 - np.exp(-(mx - .82) / .28)), mx) / np.maximum(mx, 1e-4)); im = im + (1 - im) * smooth((mx - 1.05) / 1.3) * .8; lum = im.mean(-1, keepdims=True); im = lum + (im - lum) * (1.05 if light != "day" else 1.02); im = np.clip(im, 0, 1); im = im + .10 * (im * im * (3 - 2 * im) - im); o = Image.fromarray((im * 255 + .5).astype(np.uint8)).resize(size, Image.LANCZOS)
    br = Image.fromarray((np.clip((np.asarray(o.resize((size[0] // 4, size[1] // 4), Image.BOX)).astype(f32) - 206) * 2.2, 0, 255)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(size[0] / 130)).resize(size, Image.BICUBIC); a, b = np.asarray(o).astype(f32), np.asarray(br).astype(f32); o = Image.fromarray(np.clip(255 - (255 - a) * (255 - b * .42) / 255, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.2, 45, 2))
    if name: o.save(os.path.join(OUT, name + ".png")); print(name, "%d faces, %.1f + %.1f s" % (len(FN), T1 - T0, time.time() - T1), flush=True)
    return o

# ==================== views ====================
def trunk(run):          # the way the picture looks: up the first valley, at each fork the arm that goes on straightest
    i = 0; o = [run.lines[0]]
    while True:
        k = [j for j, p in run.par.items() if p == i]
        if not k: break
        i = min(k, key=lambda j: abs(run.lines[j][-1, 0])); o.append(run.lines[i])
    g = next(g for g in run.gates if g["seg"] == i); return np.concatenate(o + ([g["way"][:, :14]] if "way" in g else []))
def peaks(run, L, steps, e, far, seed, eye=None):          # snow mountains on the empty high plateaus, never near a floor
    c = np.flatnonzero((steps > 5) & (steps < far - 3) & (e > 20) & (L >= 8) & (FZ < 0)); r = np.random.default_rng(seed + 9); c = c[np.argsort(-np.minimum(e[c], 32) + r.random(len(c)) * 9)]; o = {}; at = []
    for v in c.tolist():
        x, z = FX[v], FZ[v]
        if all((x - a) ** 2 + (z - b) ** 2 > (q + 8.5) ** 2 for a, b, q in at): h = r.uniform(11, 18) * min(1.3, .40 + e[v] / 42); w = h * r.uniform(.62, .80); at.append((x, z, w * .55)); o[v] = (h, w, int(r.integers(1 << 30)))
    return o
def some_towers(run, n):          # towers of all three sizes near the roads, on high places first, so a picture has a scale
    own = run.own >= 0; on = np.zeros(NN, bool)
    for p in run.roads().values(): on[p] = True
    free = own & (run.lev >= 0) & ~on & ~G.SOLID[run.kind] & ~np.isin(run.kind, (G.GATE, G.BROOK, G.FIELD)); near = on.copy()
    for _ in range(3): near |= near[NB].any(1)
    near &= (FX - FX[run.castle]) ** 2 + (FZ - FZ[run.castle]) ** 2 > 90; lv = run.lev; r = np.random.default_rng(run.seed + 3); q = np.flatnonzero(near & free); q = q[np.argsort(-lv[q] * .5 - r.random(len(q)) * 5)]; o = {}; at = []
    for v in q.tolist():
        if len(o) >= n: break
        size = (1, 3, 1, 1, 3, 7)[len(o) % 6]; c = {7: [v, *NB[v]], 3: [v, NB[v][1], NB[v][2]], 1: [v]}[size]
        if all(free[w] and lv[w] == lv[v] for w in c) and all((FX[v] - a) ** 2 + (FZ[v] - b) ** 2 > 60 for a, b in at) and not any(own[w] and lv[w] > lv[v] + 3 for w in NB[v]): o[v] = size; at.append((FX[v], FZ[v]))
    return o
def whole(run, far=24, towers=0, mountains=True, gates=True, hold=2):
    L, steps, e, K = run.mist(far); ids = np.flatnonzero(steps <= far); m = np.clip((steps[ids] - hold) / (far - 4), 0, 1) ** 1.3; m = np.maximum(.86 * m, smooth((steps[ids] - far + 8) / 7)); return Stage().land(run, ids, L, K, m.astype(f32), roads=[p for p in run.roads().values() if p], towers=some_towers(run, towers) if towers else {}, gates=[g["cell"] for g in run.gates if g["open"]] if gates else [], peaks=peaks(run, L, steps, e, far, run.seed) if mountains else {})
def aim(t, x, z, d): q = t[np.argmin(np.abs(np.hypot(t[:, 0] - x, t[:, 1] - z) - d) + 99 * (t[:, 1] > z - 3))]; return np.array((q[0] - x, q[1] - z)) / math.hypot(q[0] - x, q[1] - z)
def hero(run, name=None, size=(1600, 900), n=None, **k):          # low, behind the castle, looking up the valley to the light; as the land grows it steps back and up a little
    n = len(run.log) if n is None else n; q = min(1, n / 20) ** .8; t = trunk(run); cx = FX[run.castle]; x, z = cx * .4 + 6.0 * run.m, 45 + 7 * q; y = 18.5 + 11 * q; s = aim(t, x, z, 80 + 50 * q); s = s * .75 + np.array((0, -1.)) * .25; s = np.array((np.clip(s[0], -.24, .24), -1.0)); s /= np.linalg.norm(s); p = math.radians(13.6 + 3.4 * q); return render(whole(run, 38, 2 + n), (x, y, z), (x + s[0] * 50, y - 50 * math.tan(p), z + s[1] * 50), 44 + 2 * q, name, size, sunaz=aim(t, x, z, 105 + 50 * q), **k)
def arm(run, name=None, i=-1, size=(1600, 900), back=34, up=13.5, **k):          # low view up one arm, to the gate and the light behind it
    g = [g for g in run.gates if g["open"]][i]; j = g["seg"]; P = run.lines[j]; w = run.par[j]
    while w is not None and w >= 0 and len(P) < 60: P = np.concatenate([run.lines[w], P]); w = run.par[w]
    d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1])))]); a = P[np.argmin(np.abs(d - d[-1] + back))]; b = P[-2]; v = np.array((b[0] - a[0], b[1] - a[1])); v /= np.linalg.norm(v); s = np.array((math.sin(g["a"]), -math.cos(g["a"]))); s = s + v; s /= np.linalg.norm(s); return render(whole(run, 24, 4 + len(run.log)), (a[0], up + max(0, a[11]) * .7, a[1]), (a[0] + v[0] * 40, up - 40 * math.tan(math.radians(17)), a[1] + v[1] * 40), 48, name, size, sunaz=s, **k)
def game(run, name=None, at=None, size=(1600, 900), d=46, pitch=55, **k):          # the game camera: 55 degrees down, from the south
    p = math.radians(pitch); x, z = at; return render(whole(run, 16, 3 + 2 * len(run.log), False), (x, d * math.sin(p), z + d * math.cos(p)), (x, 0, z), 40, name, size, light="day", lift=-.14, **k)
def upto(seed, n, taste=None, home=None): return G.play(seed, n, taste, home=home)
def topmap(run, size=(700, 900), label=True, box=None):          # quick plan from above
    L, steps, e, K = run.mist(14); own = np.flatnonzero(run.own >= 0); x0, x1, z0, z1 = box or (FX[own].min() - 12, FX[own].max() + 12, FZ[own].min() - 14, FZ[own].max() + 6); k = min(size[0] / (x1 - x0), size[1] / (z1 - z0)); mx, mz = np.meshgrid((np.arange(size[0]) - size[0] / 2) / k + (x0 + x1) / 2, (np.arange(size[1]) - size[1] / 2) / k + (z0 + z1) / 2); v = G.cells(mx, mz); l = L[v]; H = np.maximum(l, -1.5) * STEP; c = TOPS[np.array(G.LOOKS)[np.clip(l, 0, 16)]].copy(); c[l == -1] = rgb(96, 190, 214); c[l < -1] = rgb(30, 92, 190)
    for q, cc in {G.TURF: TOPS[1], G.FOREST: rgb(40, 100, 60), G.CRYSTAL: rgb(90, 220, 255), G.ICE: rgb(160, 224, 240), G.TARN: rgb(30, 92, 190), G.BROOK: rgb(96, 190, 214), G.FALL: rgb(220, 240, 255), G.OAK: rgb(240, 160, 30), G.KING: rgb(60, 56, 80), G.RUIN: rgb(210, 200, 200), G.PIER: rgb(60, 56, 80), G.ROCKS: rgb(110, 108, 130), G.FIELD: rgb(236, 206, 100)}.items(): c[K[v] == q] = cc
    m = max(1, int(k * .9)); sh = np.clip((np.roll(np.roll(H, m, 0), m, 1) - H) * .10, -.12, .34); c = c * (1 - sh)[..., None]; w = np.clip((steps[v] - .5) / 13, 0, 1)[..., None] ** .5; c = c * (1 - w) + rgb(212, 208, 222) * w; im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); at = lambda v: ((FX[v] - (x0 + x1) / 2) * k + size[0] / 2, (FZ[v] - (z0 + z1) / 2) * k + size[1] / 2)
    for p in run.roads().values(): d.line([at(a) for a in p], fill=(255, 240, 206), width=max(2, int(k * .5)))
    for g in run.gates: a, b = at(g["cell"]); g["open"] and d.ellipse((a - 5, b - 5, a + 5, b + 5), fill=(230, 40, 30), outline=(50, 0, 0))
    a, b = at(run.castle); d.ellipse((a - 7, b - 7, a + 7, b + 7), fill=(40, 70, 200), outline="white")
    if label:
        for i, n in enumerate(run.names): q = run.own == i; a, b = at(np.flatnonzero(q)[0]); x, y = ((FX[q].mean() - (x0 + x1) / 2) * k + size[0] / 2, (FZ[q].mean() - (z0 + z1) / 2) * k + size[1] / 2); d.text((x, y), n, font=FONT(12), anchor="mm", fill="white", stroke_width=2, stroke_fill=(40, 36, 60))
    return im
def block(st, run, name, gate, turn, m, to, away=()):          # one card as a floating block, exactly as it would grow at that mouth. to: where its middle goes
    import copy
    q = copy.deepcopy(run); q.add(name, gate, turn, m); ids = np.flatnonzero(q.own == len(q.names) - 1); r = np.random.default_rng(7); x, z = (FX[ids].min() + FX[ids].max()) / 2, (FZ[ids].min() + FZ[ids].max()) / 2; off = (to[0] - x, to[1], to[2] - z); q.castle = 0
    road = [[v for v in p if q.own[v] == len(q.names) - 1] for i, p in q.roads().items() if q.gates[i]["was"] == gate]; low = -3.0 - 1.9 * r.random(len(ids)) ** 1.5; st.land(q, ids, q.lev.astype(int), q.kind, None, off, low, road, {}, [g["cell"] for g in q.gates if g["open"] and q.own[g["cell"]] == len(q.names) - 1]); return ids, off
def choose(run, picks, name=None, gate=None, size=(1600, 900), **k):          # the moment of the choice: the open mouth in front, three cards as floating blocks beyond it. picks: [(card, turn, mirror)]
    gate = run.mouths()[0] if gate is None else gate; g = run.gates[gate]; L, steps, e, K = run.mist(10); ids = np.flatnonzero((steps <= 9) & ((FZ > g["z"] - 7) | (steps < 1))); m = np.clip(steps[ids] / 9, 0, 1).astype(f32) ** .8; st = Stage().land(run, ids, L, K, m, roads=[p for p in run.roads().values() if p], towers=some_towers(run, 10), gates=[g["cell"] for g in run.gates if g["open"]], depth=-3.4)
    for (c, t, mi), (x, y, z) in zip(picks, ((-40, 6, -26), (0, 11, -40), (40, 6, -26))): block(st, run, c, gate, t, mi, (g["x"] + x, y, g["z"] + z))
    return render(st, (g["x"], 44, g["z"] + 49), (g["x"], 1.5, g["z"] - 16), 48, name, size, sunaz=(.18, -1), **k)
SHEET = [("Long Meadow", 0, 1), ("Twin Tables", 0, 1), ("The Stair", 0, 1), ("Hanging Valley", 0, 1), ("The Golden Oak", 0, 1), ("Glacier Bowl", 0, 1), ("Stone Kings", 0, 1), ("Crystal Gorge", 0, 1), ("Fortress Rock", 0, 1)]
def tile(seed, card, turn, m, size, **k):          # one card alone on a plain backdrop
    r = G.play(seed, 2, "long", home="The King's Meadow"); ok = r.places(card); p = next((a for a in ok if a[1:] == (turn, m)), ok[0]); st = Stage(); ids, off = block(st, r, card, *p, (0, 0, 0)); w = max(np.ptp(FX[ids]), 1.45 * np.ptp(FZ[ids])); d = 1.72 * w + 11; pt = math.radians(38); an = math.radians(-13)
    back = lambda x, y: rgb(238, 226, 222) * np.ones(len(np.ravel(x)))[:, None]
    return render(st, (d * math.cos(pt) * math.sin(an), d * math.sin(pt), d * math.cos(pt) * math.cos(an)), (0, .1, 1.2), 27, None, size, light="studio", back=back, **k)
if __name__ == "__main__":
    what = sys.argv[1]; seed = int(sys.argv[2]) if len(sys.argv) > 2 and what != "box" else 1; n = int(sys.argv[3]) if len(sys.argv) > 3 else 6; taste = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else None
    if what == "maps":
        im = Image.new("RGB", (6 * 330, 2 * 520))
        for i in range(12): im.paste(topmap(upto(seed + i, n, taste), (326, 516), False), (i % 6 * 330, i // 6 * 520)); ImageDraw.Draw(im).text((i % 6 * 330 + 8, i // 6 * 520 + 6), str(seed + i), font=FONT(18), fill="black")
        im.save(os.path.join(OUT, "maps.png"))
    elif what == "sheet":          # nine cards side by side; made in three goes (seed 0, 1, 2), the last one puts them together
        w, h = 533, 300
        for i in range(seed * 3, seed * 3 + 3): tile(40 + i, *SHEET[i], (w, h), ss=2.0).save(os.path.join(OUT, "tile_%d.png" % i)); print(SHEET[i][0], flush=True)
        if seed == 2:
            im = Image.new("RGB", (1600, 900), (236, 226, 224)); d = ImageDraw.Draw(im)
            for i in range(9): x, y = i % 3 * 533, i // 3 * 300; im.paste(Image.open(os.path.join(OUT, "tile_%d.png" % i)), (x, y)); d.text((x + 266, y + 278), SHEET[i][0], font=FONT(20), anchor="mm", fill=(74, 58, 84))
            im.save(os.path.join(OUT, "box_pieces.png"))
    elif what == "choose": r = upto(seed, n, taste); o = [(c, *r.places(c, among=r.mouths()[:1])[0][1:]) for c in sys.argv[5:8]] if len(sys.argv) > 7 else [(c, *(r.places(c, among=r.mouths()[:1]) or r.places(c))[0][1:]) for c in r.offers()]; print(o); choose(r, o, "choose_%d_%02d" % (seed, n))
    elif what not in ("tries", "box"):
        r = upto(seed, n, taste); tag = "%s_%d_%02d" % (what, seed, n)
        if what == "hero": hero(r, tag)
        if what == "arm": arm(r, tag)
        if what == "map": topmap(r).save(os.path.join(OUT, tag + ".png"))
        if what == "game": p = max(r.roads().values(), key=len); v = p[len(p) // 2]; game(r, tag, (FX[v], FZ[v]))
    if what == "tries":          # small quick heroes of several runs, to choose from
        w, h = 800, 450; T = time.time(); im = Image.new("RGB", (w * 3, h * 2))
        for i, a in enumerate(sys.argv[5:11]): r = upto(int(a), n, taste); q = hero(r, None, (w, h), ss=1.0); ImageDraw.Draw(q).text((8, 6), a + " " + r.homename, font=FONT(20), fill="black"); im.paste(q, (i % 3 * w, i // 3 * h)); print(a, "%.0f s" % (time.time() - T), flush=True)
        im.save(os.path.join(OUT, "tries.png"))
    if what == "box":          # the pictures for the owner: python tools/growdraw.py box NAME, one at a time
        PICS = {"run_00": (7, 0, "fan"), "run_03": (7, 3, "fan"), "run_08": (7, 8, "fan"), "run_20": (7, 20, "fan"), "other_lake": (3, 6, "fan"), "other_falls": (37, 9, "fan"), "other_kings": (10, 8, "never fork"), "other_shores": (16, 7, "right"), "other_table": (12, 10, "fan")}
        a = sys.argv[2]
        if a in PICS: r = upto(*PICS[a]); print(r.homename, r.names[1:], len(r.mouths()), "mouths"); hero(r, "box_" + a)
        if a == "game": r = upto(7, 8, "fan"); g = r.gates[1]; game(r, "box_game", (g["x"] + 5, g["z"] + 6), d=60, pitch=54)
        if a == "choose": r = upto(24, 1, "fan"); o = [(c, *r.places(c)[0][1:]) for c in r.offers()]; print(o); choose(r, o, "box_choose")
