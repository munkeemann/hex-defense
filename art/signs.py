# The little signs of what a tower's picks do (Ups) and of the kinds of enemy it has an answer to: python art/signs.py -> game/assets/ui/sign_<what>.png, seal.png, seal_empty.png, mini_air.png, mini_armor.png, mini_sight.png, mini_wheat.png
# Plain shapes, drawn eight times as large and made small, so they are smooth. x to the right, y down, from -1 to 1.
import math, os
from PIL import Image, ImageDraw, ImageFilter, ImageChops
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "assets", "ui"); N = 640
def P(l): return [(N / 2 + x * N * 0.5 * 0.84, N / 2 + y * N * 0.5 * 0.84) for x, y in l]
def W(w): return int(w * N * 0.42)
class Pen:
    def __init__(s): s.m = Image.new("L", (N, N), 0); s.d = ImageDraw.Draw(s.m)
    def fill(s, l, c=255): s.d.polygon(P(l), fill=c)
    def line(s, l, w, c=255):
        q = P(l); s.d.line(q, fill=c, width=W(w), joint="curve"); r = W(w) / 2
        for x, y in (q[0], q[-1]): s.d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    def dot(s, x, y, r, c=255): (a, b), = P([(x, y)]); r = r * N * 0.42; s.d.ellipse([a - r, b - r, a + r, b + r], fill=c)
def turn(l, a, o=(0, 0)): c, s = math.cos(a), math.sin(a); return [((x - o[0]) * c - (y - o[1]) * s + o[0], (x - o[0]) * s + (y - o[1]) * c + o[1]) for x, y in l]
def move(l, dx, dy, k=1.0): return [(x * k + dx, y * k + dy) for x, y in l]
def arc(cx, cy, r, a, b, n=40): return [(cx + r * math.cos(math.radians(a + (b - a) * i / n)), cy + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
def curve(p, n=24):                                     # soft closed outline through points
    o = []; k = len(p)
    for i in range(k):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % k], p[(i + 2) % k]
        for j in range(n): t = j / n; o.append(tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    return o
FLAME = curve([(0.02, -0.98), (0.30, -0.45), (0.62, 0.02), (0.55, 0.62), (0.0, 0.92), (-0.55, 0.62), (-0.60, 0.05), (-0.34, -0.22), (-0.16, -0.05), (-0.10, -0.55)])
INNER = curve([(0.06, 0.02), (0.28, 0.40), (0.20, 0.70), (0.0, 0.78), (-0.22, 0.68), (-0.24, 0.38), (-0.04, 0.30)])
SHIELD = [(-0.72, -0.78), (0.0, -0.95), (0.72, -0.78), (0.70, 0.05), (0.42, 0.60), (0.0, 0.95), (-0.42, 0.60), (-0.70, 0.05)]
CRACK = [(0.12, -1.1), (-0.14, -0.45), (0.18, -0.12), (-0.12, 0.30), (0.06, 1.1)]
def arrow(p, x=0.0, y0=0.85, y1=-0.9, w=0.17, h=0.42):  # a plain arrow upwards
    p.line([(x, y0), (x, y1 + 0.3)], w); p.fill([(x - h * 0.8, y1 + h * 1.15), (x, y1), (x + h * 0.8, y1 + h * 1.15)])
def star(n, a, b, o=0.0): return [((a if i % 2 == 0 else b) * math.sin(o + i * math.pi / n), -(a if i % 2 == 0 else b) * math.cos(o + i * math.pi / n)) for i in range(2 * n)]
def dmg(p):
    a = math.pi / 4; p.fill(turn([(-0.17, 0.40), (-0.17, -0.80), (0, -1.05), (0.17, -0.80), (0.17, 0.40)], a)); p.line(turn([(-0.44, 0.44), (0.44, 0.44)], a), 0.19); p.line(turn([(0, 0.50), (0, 0.92)], a), 0.18); p.dot(*turn([(0, 1.0)], a)[0], 0.14)
def wait(p):
    for y in (-0.72, -0.12, 0.48): p.fill([(0, y - 0.24), (0.72, y + 0.30), (0.72, y + 0.62), (0, y + 0.10), (-0.72, y + 0.62), (-0.72, y + 0.30)])
def rng(p): p.line(arc(0, 1.15, 1.35, -145, -35), 0.17); arrow(p, 0, 0.95, -0.98, 0.17, 0.44)
def splash(p): p.fill(star(8, 1.0, 0.52)); p.dot(0, 0, 0.27, 0)
def many(p):
    for a in (-0.52, 0, 0.52): p.line(turn([(0, 0.85), (0, -0.55)], a, (0, 0.95)), 0.13); p.fill(turn([(-0.24, -0.45), (0, -0.98), (0.24, -0.45)], a, (0, 0.95)))
def chain(p): p.fill([(0.28, -1.0), (-0.58, 0.14), (-0.08, 0.14), (-0.30, 1.0), (0.60, -0.22), (0.08, -0.22)])
def hotter(p):
    p.dot(0, 0, 0.44)
    for i in range(8): p.line(turn([(0, -0.64), (0, -0.94)], i * math.pi / 4), 0.15)
def stagger(p):
    for x, y, k in ((-0.46, 0.34, 0.54), (0.50, 0.14, 0.48), (-0.06, -0.58, 0.40)): p.fill(move(star(5, 1, 0.42), x, y, k))
def arcs(p): p.fill([(0, 0.85)] + arc(0, 0.85, 1.62, -145, -35)); [p.line([(0, 0.78)] + [arc(0, 0.85, 1.75, a, a)[0]], 0.07, 0) for a in (-117, -90, -63)]
def near(p): p.line(arc(0, 0.28, 0.62, -50, 230), 0.16); p.dot(0, 0.28, 0.20); p.line([(0, -0.95), (0, -0.52)], 0.16); p.fill([(-0.32, -0.55), (0, -0.12), (0.32, -0.55)])
def sweep(p): p.fill(arc(-0.05, 0.05, 1.0, -125, 35) + arc(-0.42, 0.30, 0.98, 18, -98)); p.line(arc(-0.42, 0.30, 0.55, -80, 5), 0.11)
def slow(p):
    for i in range(3):
        a = i * math.pi / 3; p.line(turn([(0, -0.92), (0, 0.92)], a), 0.13)
        for s in (0, math.pi): p.line(turn([(-0.25, -0.86), (0, -0.55), (0.25, -0.86)], a + s), 0.12)
def burn(p): p.fill(FLAME); p.fill(INNER, 0)
def sick(p):          # a stinking cloud, three wisps above it
    for x, y, r in ((-0.45, 0.42, 0.40), (0.05, 0.28, 0.52), (0.52, 0.46, 0.38), (0.05, 0.62, 0.36)): p.dot(x, y, r)
    for x in (-0.5, 0.05, 0.6): p.line([(x + 0.13 * math.sin(i / 20 * math.tau), -0.98 + 0.68 * i / 20) for i in range(21)], 0.12)
def blaze(p):
    for x, k in ((-0.55, 0.52), (0.56, 0.52), (0, 0.80)): p.fill(move(FLAME, x, 0.02 if k > 0.6 else 0.20, k))
    p.fill(move(INNER, 0, 0.0, 0.8), 0); p.line([(-0.9, 0.88), (0.9, 0.88)], 0.17)
def armor(p): p.fill(SHIELD); p.line(CRACK, 0.17, 0); p.fill([(-0.10, 0.28), (-0.13, 0.36), (-0.62, 0.06), (-0.50, -0.06)], 0)
def mark(p): p.fill([(0.86 * math.cos(math.radians(30 + 60 * i)), 0.98 * math.sin(math.radians(30 + 60 * i))) for i in range(6)]); p.line(CRACK, 0.17, 0); p.line([(0.16, -0.12), (0.62, 0.22)], 0.13, 0)
def knock(p):
    p.line([(-0.55, 0), (0.45, 0)], 0.24); p.fill([(0.35, -0.42), (0.95, 0), (0.35, 0.42)]); p.line([(-0.82, -0.72), (-0.82, 0.72)], 0.22)
def gold(p): p.dot(0, 0, 0.92); p.dot(0, 0, 0.70, 0); p.dot(0, 0, 0.58); p.line([(0, -0.30), (0, 0.30)], 0.15, 0)
def mend(p): p.fill(curve([(0, -0.52), (0.42, -0.86), (0.90, -0.52), (0.78, 0.08), (0.0, 0.92), (-0.78, 0.08), (-0.90, -0.52), (-0.42, -0.86)]))
def bite(p):          # a heart with a piece bitten out of it
    mend(p); [p.dot(x, y, r, 0) for x, y, r in ((0.98, -0.62, 0.34), (0.66, -0.20, 0.30), (0.92, 0.22, 0.34), (0.50, -0.84, 0.20))]
def twin(p): arrow(p, -0.42, 0.88, -0.62, 0.17, 0.40); arrow(p, 0.42, 0.62, -0.92, 0.17, 0.40)
def through(p): p.line([(-0.62, -0.12), (0.62, -0.12)], 0.20); p.line([(-0.62, 0.40), (0.62, 0.40)], 0.20); p.line([(0, 0.98), (0, -0.4)], 0.36, 0); arrow(p, 0, 0.95, -1.0, 0.17, 0.44)          # a spear through two ranks
def finish(p):
    p.line([(-0.42, 0.95), (0.30, -0.90)], 0.17); p.fill(curve([(0.16, -0.72), (0.62, -0.92), (0.96, -0.42), (0.90, 0.22), (0.42, 0.10), (-0.02, -0.18)]))
def bless(p):
    p.fill([(-0.42, 0.92), (-0.34, -0.10), (0.34, -0.10), (0.42, 0.92)]); p.fill([(-0.50, -0.08), (-0.50, -0.42), (-0.26, -0.42), (-0.26, -0.26), (-0.12, -0.26), (-0.12, -0.42), (0.12, -0.42), (0.12, -0.26), (0.26, -0.26), (0.26, -0.42), (0.50, -0.42), (0.50, -0.08)])
    for a in (-1.15, -0.6, 0, 0.6, 1.15): p.line(turn([(0, -0.72), (0, -0.98)], a, (0, 0.05)), 0.12)
def first(p):
    p.fill(arc(0, 0.35, 0.50, 180, 360)); p.line([(-0.92, 0.58), (0.92, 0.58)], 0.16)
    for a in (-1.2, -0.6, 0, 0.6, 1.2): p.line(turn([(0, -0.36), (0, -0.74)], a, (0, 0.35)), 0.14)
def freeze(p): p.fill([(0, -1.0), (0.42, -0.42), (0.30, 0.80), (-0.30, 0.80), (-0.42, -0.42)]); p.fill([(-0.86, -0.10), (-0.52, 0.20), (-0.44, 0.80), (-0.86, 0.80), (-0.98, 0.30)]); p.fill([(0.86, -0.10), (0.52, 0.20), (0.44, 0.80), (0.86, 0.80), (0.98, 0.30)]); p.line([(-0.06, -0.60), (-0.10, 0.50)], 0.09, 0)
def air(p):
    p.fill(curve([(-0.95, 0.55), (-0.80, -0.10), (-0.25, -0.62), (0.95, -0.88), (0.86, -0.42), (0.30, 0.10), (-0.30, 0.30), (-0.62, 0.72)]))
    for a in ([(0.98, -0.40), (0.62, 0.10), (0.02, 0.36), (0.10, 0.14)], [(0.70, 0.12), (0.36, 0.52), (-0.18, 0.60), (-0.10, 0.36)], [(0.40, 0.54), (0.08, 0.86), (-0.40, 0.82), (-0.30, 0.58)]): p.fill(curve(a, 12))
def sight(p):
    p.fill(arc(0, 0.72, 1.18, -143, -37) + arc(0, -0.72, 1.18, 37, 143)); p.dot(0, 0, 0.42, 0); p.dot(0, 0, 0.27)
def water(p):          # a drop over two waves
    p.fill(curve([(0, -1.0), (0.34, -0.42), (0.44, -0.02), (0.0, 0.34), (-0.44, -0.02), (-0.34, -0.42)]))
    for y in (0.50, 0.84): p.line([(-0.95 + 0.095 * i, y + 0.10 * math.sin(i * 0.94)) for i in range(21)], 0.17)
def wheat(p):          # one full ear, leaning a little
    g = curve([(0, -0.27), (0.21, 0.0), (0.0, 0.27), (-0.21, 0.0)]); lean = lambda l: turn(l, 0.12, (0, 0.9)); p.line(lean([(0, -0.5), (0, 0.98)]), 0.12)
    p.fill(lean(move(g, 0, -0.78, 0.95)))
    for y in (-0.42, -0.06, 0.30):
        for s in (-1, 1): p.fill(lean(move(turn(g, s * 0.62), s * 0.29, y, 0.92)))
def big(p): p.fill([(-0.82, 0.62), (-0.95, -0.52), (-0.44, -0.02), (0, -0.82), (0.44, -0.02), (0.95, -0.52), (0.82, 0.62)]); p.line([(-0.76, 0.80), (0.76, 0.80)], 0.15); [p.dot(x, y, 0.13) for x, y in ((-0.95, -0.60), (0, -0.90), (0.95, -0.60))]
def grow(m, r): return m.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * 5)))
def paint(m, top, low, rim, edge=16):                      # the shape, lighter above, in a dark edge that lifts it off any ground
    g = Image.linear_gradient("L").resize((N, N)); col = Image.composite(Image.new("RGB", (N, N), low), Image.new("RGB", (N, N), top), g)
    out = Image.new("RGBA", (N, N), rim + (0,)); out.putalpha(grow(m, edge)); col = col.convert("RGBA"); col.putalpha(m); return Image.alpha_composite(out, col)
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def save(i, n, px): i.resize((px, px), Image.LANCZOS).save(os.path.join(OUT, n + ".png"))
SIGNS = {"bite": bite, "dmg": dmg, "wait": wait, "range": rng, "splash": splash, "many": many, "chain": chain, "hotter": hotter, "stagger": stagger, "arc": arcs, "near": near, "sweep": sweep, "slow": slow, "burn": burn, "sick": sick, "blaze": blaze, "armor": armor, "mark": mark, "knock": knock, "gold": gold, "mend": mend, "twin": twin, "through": through, "finish": finish, "bless": bless, "first": first, "freeze": freeze, "air": air, "sight": sight, "big": big, "water": water}
if __name__ == "__main__":
    for n, f in SIGNS.items(): p = Pen(); f(p); save(paint(p.m, rgb("fff6dc"), rgb("f0cf86"), (18, 14, 34)), "sign_" + n, 80)
    for n, f, a, b in (("air", air, "f0d4ff", "c98cf2"), ("armor", armor, "f2f5fa", "aeb9cb"), ("sight", sight, "e2e8ff", "9fb0e6"), ("water", water, "c4f1ff", "4cb8ee"), ("bite", bite, "ffd9fa", "f07fe0")): p = Pen(); f(p); save(paint(p.m, rgb(a), rgb(b), (12, 14, 34), 20), "mini_" + n, 88)
    p = Pen(); wheat(p); i = paint(p.m, rgb("fff09a"), rgb("f2a81e"), (12, 14, 34), 16); i = i.crop(i.getbbox()); i.resize((round(88 * i.width / i.height), 88), Image.LANCZOS).save(os.path.join(OUT, "mini_wheat.png"))          # as narrow as it is, like the other goods
    six = lambda r: [(r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i))) for i in range(6)]
    for n, rim, rim2, c1, c2 in (("seal", "ffe39a", "c08a2e", "3a5fb4", "1c2f6e"), ("seal_empty", "6f7896", "4b5370", "232b45", "171d33")):
        out = Pen(); out.fill(six(1.16)); inn = Pen(); inn.fill(six(0.98)); a = paint(out.m, rgb(rim), rgb(rim2), (10, 10, 26), 14); g = Image.linear_gradient("L").resize((N, N)); e = Image.composite(Image.new("RGB", (N, N), rgb(c2)), Image.new("RGB", (N, N), rgb(c1)), g).convert("RGBA"); e.putalpha(inn.m); save(Image.alpha_composite(a, e), n, 96)
