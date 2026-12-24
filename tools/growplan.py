"""Draws what tools/growstat.sh draw has measured: every card and home from above, north up, with the road as enemies walk it, its other way where it parts, gates and heights: out/growplan.png (python tools/growplan.py [columns])"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); D = json.load(open("out/growplan.json", encoding="utf-8")); S3 = 3 ** .5; Z = 9.5; W = 440; H = 440; COLS = int(sys.argv[1]) if len(sys.argv) > 1 else 6
F = ImageFont.truetype("arialbd.ttf", 19); FS = ImageFont.truetype("arial.ttf", 14)
GROUND = {-2: "#3b6f9c", -1: "#7fb2cf", 0: "#9cc46a", 1: "#83b356", 2: "#b9c667", 3: "#cdb863", 4: "#b58d5a"}
def colour(l, k):
    if k in (5, 6): return "#3f86bd"          # tarn, falls
    if k == 15: return "#8fc4dc"
    if k == 1: return "#2f6a35"
    if k == 4: return "#cfe9f4"
    if k == 16: return "#e0b56a" if l < 6 else "#e8a24e"
    if k == 14 and l > 3: return "#a8d977"
    return GROUND.get(l) or ("#8d8577" if l < 10 else "#e9edf2")
def tint(c, f): c = c.lstrip("#"); return tuple(max(0, min(255, int(int(c[i:i + 2], 16) * f))) for i in (0, 2, 4))
def at(c, r): return 1.5 * c, S3 * (r + .5 * (c & 1))
all_ = [p for k in D for p in D[k][:int(os.environ.get("EACH", 1))]]; rows = -(-len(all_) // COLS); im = Image.new("RGB", (COLS * W, rows * H), "#20242e"); d = ImageDraw.Draw(im)
for n, p in enumerate(all_):
    xy = [at(c[0], c[1]) for c in p["cells"] if c[4]]; mx = (min(x for x, _ in xy) + max(x for x, _ in xy)) / 2; mz = (min(z for _, z in xy) + max(z for _, z in xy)) / 2; hi = max(max(x for x, _ in xy) - min(x for x, _ in xy), max(z for _, z in xy) - min(z for _, z in xy)) + 3; q = min(Z, (H - 40) / hi); ox = n % COLS * W + W / 2; oz = n // COLS * H + H / 2 + 14
    pt = lambda c, r: (ox + (at(c, r)[0] - mx) * q, oz + (at(c, r)[1] - mz) * q)
    lev = {(c[0], c[1]): c[2] for c in p["cells"]}
    for c, r, l, k, new, fl in p["cells"]:
        x, z = pt(c, r)
        if not (n % COLS * W + 4 < x < (n % COLS + 1) * W - 4 and n // COLS * H + 26 < z < (n // COLS + 1) * H - 4): continue
        f = 1.0 if new else .55; d.polygon([(x + q * .97 * math.cos(a * math.pi / 3), z + q * .97 * math.sin(a * math.pi / 3)) for a in range(6)], fill=tint(colour(l, k), f * (1 + .02 * max(0, l - 4))))
        up = lev.get((c, r - 1)); 
        if l > 1 and (lev.get((c, r + 1), l) <= l - 3): d.line([(x - q * .5, z + q * .84), (x + q * .5, z + q * .84)], fill="#3a2f28", width=3)
        if k in (2, 3, 8, 9, 10, 11, 12): d.ellipse([x - q * .55, z - q * .55, x + q * .55, z + q * .55], fill={2: "#56e0ff", 3: "#6b6660", 8: "#ffc62e", 9: "#f3f0ff", 10: "#53402f", 11: "#4a4038", 12: "#ffffff"}[k])
    for y in p["splits"]:
        for w in y["ways"]:
            for v in [y["from"], *w, y["to"]]: x, z = pt(*v); d.ellipse([x - 6, z - 6, x + 6, z + 6], outline="#ffffff", width=3)
    for road in p["roads"] + p.get("others", []): d.line([pt(*v) for v in road], fill="#c4262e", width=5, joint="curve"); x, z = pt(*road[0]); d.rectangle([x - 7, z - 7, x + 7, z + 7], fill="#c4262e", outline="#fff")
    d.text((n % COLS * W + 8, n // COLS * H + 5), p["card"], font=F, fill="#fff"); d.text((n % COLS * W + 8 + d.textlength(p["card"], F) + 8, n // COLS * H + 9), "%d steps, turn %d%s" % (p["steps"], p["turn"], "" if p["mirror"] > 0 else ", mirrored"), font=FS, fill="#b9c0cc")
im.save("out/growplan.png"); print("out/growplan.png", im.size)
