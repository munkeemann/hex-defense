"""The ground and the reach of every tower as one picture: python tools/shapes.py [out.png]   (first: godot --headless --path game --script res://shapes.gd -- --x)"""
import json, math, sys, os
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); D = json.load(open("out/shapes.json")); S3 = 3**.5
f = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n); W, H = 470, 470; im = Image.new("RGB", (W*4, H*3), "#1d2233"); d = ImageDraw.Draw(im); C = ["", "#8fb0d8", "#7fd0a0", "#e6b84a", "#e87a6a"]
for i, (k, turns) in enumerate(sorted(D["towers"].items(), key=lambda q: (D["data"][q[0]]["tier"], len(q[1][0]["on"])))):
    t = turns[0]; T = D["data"][k]; ox, oy = (i % 4)*W, (i//4)*H; pts = [(1.5*x, S3*(y+.5*(x & 1))) for x, y in t["on"]+t["sees"]]
    x0, x1, y0, y1 = min(p[0] for p in pts)-1.2, max(p[0] for p in pts)+1.2, min(p[1] for p in pts)-1.2, max(p[1] for p in pts)+1.2; s = min((W-30)/(x1-x0), (H-90)/(y1-y0), 34)
    cx, cy = ox+W/2-(x0+x1)/2*s, oy+(H+60)/2-(y0+y1)/2*s
    def hexa(c, fill, line): x, z = 1.5*c[0], S3*(c[1]+.5*(c[0] & 1)); d.polygon([(cx+(x+.95*math.cos(a*math.pi/3))*s, cy+(z+.95*math.sin(a*math.pi/3))*s) for a in range(6)], fill=fill, outline=line)
    for c in t["sees"]: hexa(c, "#31517e", "#4f7fc0")
    for c in t["on"]: hexa(c, C[T["tier"]], "#ffffff")
    m, fr = t["mid"], t["front"]; a = (cx+m[0]*s, cy+m[1]*s); b = (a[0]+fr[0]*s*1.5, a[1]+fr[1]*s*1.5); d.line([a, b], fill="#ffffff", width=4); d.ellipse([a[0]-5, a[1]-5, a[0]+5, a[1]+5], fill="white"); d.ellipse([b[0]-7, b[1]-7, b[0]+7, b[1]+7], fill="#ffdf70")
    d.text((ox+14, oy+8), f'{"I II III IV".split()[int(T["tier"])-1]}  {T["name"]}', font=f(25), fill=C[T["tier"]]); d.text((ox+14, oy+40), f'{T["shape"]}, {len(t["on"])} hex, range {T["range"]}, {T["kind"]}', font=f(16), fill="#b9c3da")
out = sys.argv[1] if len(sys.argv) > 1 else "out/shapes.png"; im.save(out); print(out)
