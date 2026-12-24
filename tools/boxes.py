"""Exact block models as layout guides for round 5 (drawn on the processor in a second or two): python tools/boxes.py   -> concept/round5/ref/box_*.png
The land comes from tools/valley.py of the branch d2-ridge; heights above the foothills are stretched to compare low, high and colossal ridges."""
import sys, os, math, io, contextlib, subprocess
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "..", "concept", "round5", "ref"); S3 = 3 ** .5; LV = .7
COL = {"deep": (34, 84, 168), "bed": (90, 190, 215), 0: (142, 196, 72), 1: (104, 164, 62), 2: (206, 172, 66), 3: (150, 98, 62), 4: (150, 152, 164), 5: (242, 246, 252)}
xz = lambda v: (1.5 * v[0], S3 * (v[1] + .5 * (v[0] & 1)))
def draw(name, columns, eye, at, fov, size=(1600, 900), extra=(), sky=(196, 216, 232), fog=0.0):
    """name: a file, or a word for concept/round5/ref/box_<word>.png. columns: (x, z, top, bottom, colour). extra: (x, z, radius, bottom, top, colour, sides)"""
    W, Hh = size; im = Image.new("RGB", (W * 2, Hh * 2), sky); d = ImageDraw.Draw(im)
    f = [at[i] - eye[i] for i in range(3)]; n = math.hypot(*f); f = [a / n for a in f]; r = [-f[2], 0, f[0]]; n = math.hypot(*r); r = [a / n for a in r]; u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    k = Hh / math.tan(math.radians(fov / 2))
    def p(x, y, z):
        q = (x - eye[0], y - eye[1], z - eye[2]); a = sum(q[i] * f[i] for i in range(3))
        return None if a < .5 else (W + k * sum(q[i] * r[i] for i in range(3)) / a, Hh - k * sum(q[i] * u[i] for i in range(3)) / a)
    items = [(x, z, 1.0, b, t, c, 6) for x, z, t, b, c in columns] + list(extra)
    for x, z, rad, b, t, c, m in sorted(items, key=lambda i: -math.hypot(i[0] - eye[0], i[1] - eye[2]) + (0 if i[2] == 1.0 else 1.3)):
        far = min(.85, max(0, math.hypot(x - eye[0], z - eye[2]) - 60) * fog); mix = lambda col, s: tuple(int(min(255, a * s) * (1 - far) + g * far) for a, g in zip(col, sky))
        ring = [(x + rad * math.cos(2 * math.pi * i / m), z + rad * math.sin(2 * math.pi * i / m)) for i in range(m)]
        top = [p(a, t, e) for a, e in ring]; low = [p(a, b, e) for a, e in ring]
        if None in top or None in low: continue
        for i in range(m):
            j = (i + 1) % m; mx, mz = (ring[i][0] + ring[j][0]) / 2 - x, (ring[i][1] + ring[j][1]) / 2 - z
            if mx * (eye[0] - x) + mz * (eye[2] - z) <= 0: continue
            d.polygon([top[i], top[j], low[j], low[i]], fill=mix(c if rad < 1 else (118, 82, 58) if c[2] < 140 and c != COL["deep"] else (124, 128, 142), .62 + .3 * max(0, -mx / rad)))
            if rad == 1:
                for q in range(1, int((t - b) / LV) + 1):
                    y = t - q * LV; e1, e2 = p(*ring[i][:1], y, ring[i][1]), p(ring[j][0], y, ring[j][1])
                    if y > b and e1 and e2: d.line([e1, e2], fill=mix((70, 54, 46), 1), width=2)
        d.polygon(top, fill=mix(c, 1.0), outline=mix(c, .72))
    im.resize(size, Image.LANCZOS).save(name if name.endswith(".png") else os.path.join(OUT, "box_%s.png" % name))
def land():
    d = os.path.join(OUT, "..", "..", "..", "out", "ridge_tools"); os.makedirs(d, exist_ok=True); g = os.path.join(H, "..", "..", "hex-wt", "ridge", "tools")
    for n in ("valley.py", "room.py"): open(os.path.join(d, n), "w", encoding="utf-8").write(open(os.path.join(g, n), encoding="utf-8").read())
    sys.path.insert(0, d)
    with contextlib.redirect_stdout(io.StringIO()): import valley
    return valley
def vale():
    v = land(); h = {(c, r): v.h.get((c, r), None) for c in range(-10, v.W + 10) for r in range(-34, v.H + 4)}
    h = {k: (v.paint((k[0], max(k[1], -4))) if x is None else x) for k, x in h.items()}
    look = lambda l: "deep" if l < -1 else "bed" if l < 0 else v.LOOKS[min(l, len(v.LOOKS) - 1)]
    road = set(v.m["road"][0]); cx, cz = xz(v.CASTLE)
    def scene(name, peak, eye, at, fov, fog=.012):
        hi = max(h.values()); up = lambda l: l if l <= 2 else 2 + (l - 2) * (peak - 2) / (hi - 2)
        col = [(*xz(k), up(l) * LV, (min([up(h[n]) for n in v.ring(k) if n in h] + [up(l)]) - 1.2) * LV, (224, 208, 176) if k in road and l >= 0 else COL[look(l)]) for k, l in h.items()]
        g = LV; ex = [(cx, cz, 2.0, g, g + 1.7, (236, 232, 224), 6), (cx, cz, .9, g + 1.7, g + 4.4, (40, 70, 190), 6)] + [(cx + 2 * math.cos(a * math.pi / 3), cz + 2 * math.sin(a * math.pi / 3), .55, g, g + 2.9, (40, 70, 190), 6) for a in range(6)]
        sx, sz = xz(v.SPAWN[0]); ex.append((sx, sz, .9, 0, 3.0, (200, 30, 30), 6))
        for c, r in ((16, 14), (20, 16), (8, 9), (31, 11)):
            if (c, r) in h: x, z = xz((c, r)); y = up(h[c, r]) * LV; ex.append((x, z, .55, y, y + 2.2, (40, 70, 190), 6))
        draw(name, col, eye, at, fov, extra=ex, fog=fog)
    low = ((28.5, 17, 72), (29.5, 3.5, 20), 38)
    scene("h8", 8, *low); scene("h16", 16, *low); scene("h32", 32, *low); scene("game", 22, (28.5, 46, 62), (28.5, 2, 23), 40, .004)
def sizes():
    cells = {(c, r) for c in range(-1, 14) for r in range(0, 9)}; one = [(1, 5), (6, 7)]; three = [[(3, 2), (4, 2), (4, 1)], [(4, 6), (3, 6), (3, 5)]]; c0 = (9, 3)
    ring = lambda v: [(v[0] + a, v[1] + b) for a, b in ([(0, -1), (0, 1), (1, 0), (1, -1), (-1, 0), (-1, -1)] if v[0] % 2 == 0 else [(0, -1), (0, 1), (1, 1), (1, 0), (-1, 1), (-1, 0)])]
    paint = {**{v: (90, 130, 240) for v in one}, **{v: (235, 150, 60) for g in three for v in g}, **{v: (245, 225, 120) for v in [c0] + ring(c0)}}
    col = [(*xz(v), 0, -4, paint.get(v, COL[0])) for v in cells] + [(*xz((c, r)), 6 + (c * 7 + r * 3) % 3, -4, COL[4]) for c in range(-3, 14) for r in range(-3, 0)]
    mid = lambda g: tuple(sum(xz(v)[i] for v in g) / len(g) for i in (0, 1)); ex = []
    for v in one: x, z = xz(v); ex += [(x, z, .5, 0, 2.6, (236, 232, 224), 12), (x, z, .62, 2.6, 3.4, (40, 70, 190), 12)]
    x, z = mid(three[0]); ex += [(x, z, .95, 0, 5.0, (232, 232, 238), 12)]
    x, z = mid(three[1]); ex += [(x, z, .97, 0, 2.4, (150, 96, 50), 12)]
    x, z = xz(c0); ex += [(x, z, 2.0, 0, 3.4, (240, 236, 226), 12), (x, z, .98, 3.4, 9.0, (240, 236, 226), 12), (x, z, .99, 9.0, 10.4, (40, 70, 190), 12)]
    draw("sizes", col, (9.5, 17, 27), (9.0, 1.6, 6.5), 40, extra=ex, sky=(206, 222, 234))
def profile():
    lv = [16, 16, 16, 11, 11, 11, 6, 6, 2, 2, 1, 1, 0, 0, 0, 0, 0, -1, -1, 0, 0, 0, 0, 0, 1, 1, 2, 2, 5, 5, 5, 10, 10, 10, 15, 15]; c = lambda i, l: COL["deep"] if l < 0 else COL[0 if l == 0 else 1 if l == 1 else 2 if l == 2 else 3 if l < 8 else 4 if l < 14 else 5]
    col = [(1.5 * i, S3 * (.5 * (i & 1) + r), l * LV * 1.25, -3.4, c(i, l)) for i, l in enumerate(lv) for r in (0, 1)]; ex = []
    def t(i, hh, rad, cc): x = 1.5 * i; y = lv[i] * LV * 1.25; ex.append((x, S3 * .5, rad, y, y + hh, cc, 12))
    t(13, 3.2, .98, (40, 70, 190)); t(7, 2.4, .6, (40, 70, 190)); t(4, 2.4, .6, (40, 70, 190)); t(29, 2.4, .6, (40, 70, 190)); t(32, 2.4, .6, (40, 70, 190)); [t(i, 1.0, .3, (60, 40, 40)) for i in (20, 21, 22, 23)]
    draw("profile", col, (26, 15, 74), (26, 4.6, 0), 21, size=(1890, 810), extra=ex, sky=(204, 214, 224))
if __name__ == "__main__":
    for f in (vale, sizes, profile):
        if len(sys.argv) < 2 or f.__name__ in sys.argv: f()
