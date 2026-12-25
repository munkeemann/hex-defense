"""The Red Thane's pictures on the screen: portrait_thane, thane (beside the title) and drape_thane.
  python art/build.py ui.py --only=back; python art/build.py thane.py --only=thane --faces; python art/thane_ui.py
A painted bust_thane.png (1024 square) or hero_thane.png (1000 square), cut out, in art/painted goes before the render, as in ui.py."""
import os, math
import numpy as np
from PIL import Image, ImageFilter, ImageChops, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, "shots", "ui"); PAINT = os.path.join(HERE, "painted"); DST = os.path.join(HERE, "..", "game", "assets", "ui"); L = Image.LANCZOS
def raw(n): p = os.path.join(PAINT, n+".png"); return Image.open(p if os.path.exists(p) else os.path.join(RAW, n+".png")).convert("RGBA")
def save(i, n):
    i.save(os.path.join(DST, n+".png"), optimize=True); p = os.path.join(DST, n+".png.import"); print(n, i.size)
    if not os.path.exists(p): open(p, "w", newline="\n").write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\ncompress/mode=0\nmipmaps/generate=true\nprocess/fix_alpha_border=true\ndetect_3d/compress_to=0\n')
def shadow(i):          # these two as in ui.py, bake()
    a = i.getchannel("A"); s = Image.new("L", i.size, 0)
    for dy, blur, op in ((3, 1.6, .50), (7, 5, .42)): t = Image.new("L", i.size, 0); t.paste(a, (0, dy*2)); t = t.filter(ImageFilter.GaussianBlur(blur*2)).point(lambda v, o=op: int(v*o)); s = ImageChops.screen(s, t)
    b = Image.new("RGBA", i.size, (8, 12, 34, 0)); b.putalpha(s); b.alpha_composite(i); return b
def outline(i, line, blur, drop, k):
    a = i.getchannel("A"); s = Image.new("L", i.size, 0); s.paste(a, (0, drop)); s = s.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, int(v*k))); l = a.filter(ImageFilter.GaussianBlur(line)).point(lambda v: min(255, int(v*2.2))); s = ImageChops.lighter(s, l.point(lambda v: int(v*.86)))
    b = Image.new("RGBA", i.size, (7, 10, 28, 0)); b.putalpha(s); b.alpha_composite(i); return b
def redden(i, deep=1.0):
    """everything blue becomes the red of his house, gold and marble stay"""
    a = np.asarray(i).astype(np.float32).copy(); r, g, b = a[..., 0], a[..., 1], a[..., 2]; k = np.clip(((b-np.maximum(r, g))/np.maximum(b, 1)-.22)/.14, 0, 1)[..., None]; v = b/255
    red = np.stack([255*np.clip(v*1.12, 0, 1), 255*np.clip(v*.26+np.maximum(v-.62, 0)*1.1, 0, 1), 255*np.clip(v*.17+np.maximum(v-.7, 0)*.7, 0, 1)], -1)*deep; a[..., :3] = a[..., :3]*(1-k)+red*k; return Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA")
def portrait():
    t = shadow(redden(raw("back"))); W, H = t.size; up = 40; o = Image.new("RGBA", (W, H+up), 0); o.alpha_composite(t, (0, up)); k = 330; h = outline(raw("bust_thane").resize((k, k), L), 1.6, 5, 3, .7); cx, cy, r = W/2, up+H/2, 166-27-9
    hexa = lambda s: [((cx+r*s*math.cos(math.radians(60*i)))*4, (cy+r*s*math.sin(math.radians(60*i)))*4) for i in range(6)]; big = lambda: Image.new("L", (W*4, (H+up)*4), 0)
    y, x = np.mgrid[0:H+up, 0:W].astype(np.float32); g = np.zeros((H+up, W, 4), "uint8"); g[..., :3] = (255, 150, 84); g[..., 3] = (np.clip(1-np.hypot((x-cx)/125, (y-cy+22)/118), 0, 1)**1.1*150).astype("uint8"); hx = big(); ImageDraw.Draw(hx).polygon(hexa(1.008), fill=255); gi = Image.fromarray(g, "RGBA"); gi.putalpha(ImageChops.multiply(gi.getchannel("A"), hx.resize(o.size, L))); o.alpha_composite(gi)
    lay = Image.new("RGBA", o.size, 0); lay.alpha_composite(h, (round(cx-k*.5), round(cy+15-k*.555))); m = big(); d = ImageDraw.Draw(m); d.polygon(hexa(1.0), fill=255); d.rectangle(((cx-72)*4, 0, (cx+72)*4, (cy-60)*4), fill=255); lay.putalpha(ImageChops.multiply(lay.getchannel("A"), m.resize(o.size, L))); o.alpha_composite(lay)
    ring = big(); d = ImageDraw.Draw(ring); d.rectangle((0, (cy-14)*4, W*4, (H+up)*4), fill=255); d.polygon(hexa(1.022), fill=0); f = Image.new("RGBA", o.size, 0); f.alpha_composite(t, (0, up)); f.putalpha(ImageChops.multiply(f.getchannel("A"), ring.resize(o.size, L))); o.alpha_composite(f); save(o, "portrait_thane")
def drape():
    """the Marshal's cloth in red, and on it a hammer over an anvil's flame instead of the star"""
    i = Image.open(os.path.join(DST, "drape.png")).convert("RGBA"); a = np.asarray(i).astype(np.float32).copy(); y0, y1 = 82, 394; x0, x1 = 100, 424; plain = a[400:430, x0:x1].mean(0); k = np.clip(np.minimum(np.arange(y0, y1)-y0, y1-1-np.arange(y0, y1))/10, 0, 1)[:, None, None]
    top = a[70:80, x0:x1].mean(0); w = np.linspace(0, 1, y1-y0)[:, None, None]; a[y0:y1, x0:x1] = a[y0:y1, x0:x1]*(1-k)+(top*(1-w)+plain*w)*k; a[..., 3] = np.asarray(i)[..., 3]; i = redden(Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA"))
    S = 4; m = Image.new("L", (i.width*S, i.height*S), 0); d = ImageDraw.Draw(m); cx, cy = 262, 238; q = lambda *p: d.polygon([((cx+x)*S, (cy+y)*S) for x, y in p], fill=255)
    for r, w_ in ((146, 3), (134, 7)): d.ellipse(((cx-r)*S, (cy-r)*S, (cx+r)*S, (cy+r)*S), outline=255, width=w_*S)
    q((-74, -84), (-60, -96), (60, -96), (74, -84), (74, -34), (60, -22), (-60, -22), (-74, -34)); q((-13, -22), (13, -22), (13, 84), (-13, 84)); q((-21, 84), (21, 84), (24, 94), (0, 112), (-24, 94))
    for s in (-1, 1): d.line([((cx+s*46)*S, (cy-96)*S), ((cx+s*46)*S, (cy-22)*S)], fill=0, width=5*S)
    m = m.resize(i.size, L).filter(ImageFilter.GaussianBlur(.6)); b = np.asarray(i).astype(np.float32).copy(); s = (np.asarray(m)/255.0)[..., None]; b[..., :3] = b[..., :3]*(1-s)+np.clip(b[..., :3]*np.array([1.28, 1.9, 1.7])+np.array([22, 26, 14]), 0, 255)*s; save(Image.fromarray(b.astype("uint8"), "RGBA"), "drape_thane")
if __name__ == "__main__": portrait(); save(outline(raw("hero_thane"), 2, 6, 4, .7), "thane"); drape(); save(redden(Image.open(os.path.join(DST, "chip_castle.png")).convert("RGBA"), .72), "chip_castle_thane")
