"""Draws what tools/roads3.sh draw has measured: Three Roads from above, step by step, north up: red the roads of the enemies, white the old side roads, thin the middle of the valleys, dotted the ways that stay free: out/roads3.png"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); D = json.load(open("out/roads3.json", encoding="utf-8")); S3 = 3 ** .5; W = 520; H = 520; COLS = int(sys.argv[1]) if len(sys.argv) > 1 else 5
F = ImageFont.truetype("arialbd.ttf", 19); GROUND = {-2: "#3b6f9c", -1: "#7fb2cf", 0: "#9cc46a", 1: "#83b356", 2: "#b9c667", 3: "#cdb863", 4: "#b58d5a"}
def colour(l, k):
    if k in (5, 6): return "#3f86bd"
    if k in (1, 4, 15): return {1: "#2f6a35", 4: "#cfe9f4", 15: "#8fc4dc"}[k]
    if k == 16: return "#e0b56a"
    return GROUND.get(l) or ("#8d8577" if l < 10 else "#e9edf2")
def tint(c, f): c = c.lstrip("#"); return tuple(max(0, min(255, int(int(c[i:i + 2], 16) * f))) for i in (0, 2, 4))
at = lambda c, r: (1.5 * c, S3 * (r + .5 * (c & 1)))
im = Image.new("RGB", (COLS * W, -(-len(D) // COLS) * H), "#20242e"); d = ImageDraw.Draw(im); n = -1
for p in D:
    n += 1
    if p["name"].startswith("seed") and len(D) > sum(q["name"].startswith("seed") for q in D) and n % COLS: n += COLS - n % COLS
    if n // COLS * H + H > im.size[1]: old = im; im = Image.new("RGB", (COLS * W, n // COLS * H + H), "#20242e"); im.paste(old); d = ImageDraw.Draw(im)
    xy = [at(c[0], c[1]) for c in p["cells"]]; x0 = min(x for x, _ in xy); x1 = max(x for x, _ in xy); z0 = min(z for _, z in xy); z1 = max(z for _, z in xy); q = min(6.0, (W - 20) / (x1 - x0), (H - 40) / (z1 - z0)); ox = n % COLS * W + W / 2 - (x0 + x1) / 2 * q; oz = n // COLS * H + H / 2 + 10 - (z0 + z1) / 2 * q
    pt = lambda x, z: (ox + x * q, oz + z * q)
    for c, r, l, k, new, _ in p["cells"]:
        x, z = pt(*at(c, r)); d.polygon([(x + q * .97 * math.cos(a * math.pi / 3), z + q * .97 * math.sin(a * math.pi / 3)) for a in range(6)], fill=tint(colour(l, k), (1.0 if new else .72) * (1 + .02 * max(0, l - 4))))
        if k in (2, 3, 8, 9, 10, 11, 12, 18): d.ellipse([x - q * .6, z - q * .6, x + q * .6, z + q * .6], fill={2: "#56e0ff", 3: "#6b6660", 8: "#ffc62e", 9: "#f3f0ff", 10: "#53402f", 11: "#4a4038", 12: "#ffffff", 18: "#ffd040"}[k])
    for w in p["ways"]: 
        for v in w: x, z = pt(*v); d.ellipse([x - 1, z - 1, x + 1, z + 1], fill="#ffffff")
    for w in p["lines"]: d.line([pt(*v) for v in w], fill="#304050", width=1)
    for road in p["old"]: d.line([pt(*at(*v)) for v in road], fill="#f0e8d0", width=3)
    for road in p["roads"]: d.line([pt(*at(*v)) for v in road], fill="#c4262e", width=4); x, z = pt(*at(*road[0])); d.rectangle([x - 6, z - 6, x + 6, z + 6], fill="#c4262e", outline="#fff")
    d.text((n % COLS * W + 8, n // COLS * H + 5), p["name"], font=F, fill="#fff")
im.save("out/roads3.png"); print("out/roads3.png", im.size)
