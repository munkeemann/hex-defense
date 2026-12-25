"""The Green Druid's pictures on the screen: portrait_druid, druid (beside the title), drape_druid and chip_castle_druid (the castle at its grandest): the Marshal's frame and cloth in moss green and old gold.
  python art/build.py ui.py --only=back; python art/druid_ui.py
Figure and portrait are cut from the owner's painting (art/druid_cut.py makes art/painted/hero_druid.png and bust_druid.png)."""
from thane_ui import *
def mossy(i, deep=1.0):
    """everything blue becomes moss green, gold stays"""
    a = np.asarray(i).astype(np.float32).copy(); r, g, b = a[..., 0], a[..., 1], a[..., 2]; k = np.clip(((b-np.maximum(r, g))/np.maximum(b, 1)-.22)/.14, 0, 1)[..., None]; v = b/255; hi = np.maximum(v-.62, 0)
    m = np.stack([255*np.clip(v*.40+hi*.75, 0, 1), 255*np.clip(v*.62+hi*.60, 0, 1), 255*np.clip(v*.17+hi*.35, 0, 1)], -1)*deep; a[..., :3] = a[..., :3]*(1-k)+m*k; return Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA")
def portrait():          # as in tollkeeper_ui.py; behind them the evening over the valley; the owl looks over the frame
    t = shadow(mossy(raw("back"))); W, H = t.size; up = 40; o = Image.new("RGBA", (W, H+up), 0); o.alpha_composite(t, (0, up)); k = 334; h = outline(raw("bust_druid").resize((k, k), L), 1.6, 5, 3, .7); cx, cy, r = W/2, up+H/2, 166-27-9
    hexa = lambda s: [((cx+r*s*math.cos(math.radians(60*i)))*4, (cy+r*s*math.sin(math.radians(60*i)))*4) for i in range(6)]; big = lambda: Image.new("L", (W*4, (H+up)*4), 0)
    y, x = np.mgrid[0:H+up, 0:W].astype(np.float32); g = np.zeros((H+up, W, 4), "uint8"); g[..., :3] = (255, 220, 140); g[..., 3] = (np.clip(1-np.hypot((x-cx+40)/140, (y-cy+20)/122), 0, 1)*165).astype("uint8"); hx = big(); ImageDraw.Draw(hx).polygon(hexa(1.008), fill=255); gi = Image.fromarray(g, "RGBA"); gi.putalpha(ImageChops.multiply(gi.getchannel("A"), hx.resize(o.size, L))); o.alpha_composite(gi)
    lay = Image.new("RGBA", o.size, 0); lay.alpha_composite(h, (round(cx-k*.505), round(cy+15-k*.50))); m = big(); d = ImageDraw.Draw(m); d.polygon(hexa(1.0), fill=255); d.rectangle(((cx-72)*4, 0, (cx+165)*4, (cy-14)*4), fill=255); lay.putalpha(ImageChops.multiply(lay.getchannel("A"), m.resize(o.size, L))); o.alpha_composite(lay)
    ring = big(); d = ImageDraw.Draw(ring); d.rectangle((0, (cy-14)*4, W*4, (H+up)*4), fill=255); d.polygon(hexa(1.022), fill=0); f = Image.new("RGBA", o.size, 0); f.alpha_composite(t, (0, up)); f.putalpha(ImageChops.multiply(f.getchannel("A"), ring.resize(o.size, L))); o.alpha_composite(f); save(o, "portrait_druid")
def drape():
    """moss green cloth between gold hems, on it an owl's face in a wreath of oak leaves"""
    i = Image.open(os.path.join(DST, "drape.png")).convert("RGBA"); a = np.asarray(i).astype(np.float32).copy(); y0, y1 = 82, 394; x0, x1 = 100, 424; plain = a[400:430, x0:x1].mean(0); k = np.clip(np.minimum(np.arange(y0, y1)-y0, y1-1-np.arange(y0, y1))/10, 0, 1)[:, None, None]
    top = a[70:80, x0:x1].mean(0); w = np.linspace(0, 1, y1-y0)[:, None, None]; a[y0:y1, x0:x1] = a[y0:y1, x0:x1]*(1-k)+(top*(1-w)+plain*w)*k; a[..., 3] = np.asarray(i)[..., 3]; i = mossy(Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA"), .82)
    S = 4; m = Image.new("L", (i.width*S, i.height*S), 0); d = ImageDraw.Draw(m); cx, cy = 262, 238; q = lambda P, f=255: d.polygon([((cx+x)*S, (cy+y)*S) for x, y in P], fill=f); disc = lambda x, y, r, f: d.ellipse(((cx+x-r)*S, (cy+y-r)*S, (cx+x+r)*S, (cy+y+r)*S), fill=f)
    d.ellipse(((cx-126)*S, (cy-126)*S, (cx+126)*S, (cy+126)*S), outline=255, width=4*S)          # the wreath: lobed leaves on a ring, open at the top
    side = [(0, 0), (.16, 5), (.24, 11), (.34, 7), (.46, 14), (.56, 8), (.70, 12), (.80, 6), (1, 0)]
    for s in (1, -1):
        for n in range(8):
            b = math.radians(90-s*(10+n*20)); c = (126*math.cos(b), 126*math.sin(b)); t = b-s*math.pi/2+s*(.42 if n % 2 else -.42); u = (math.cos(t), math.sin(t)); l = 44; q([(c[0]+u[0]*x*l-u[1]*y, c[1]+u[1]*x*l+u[0]*y) for x, y in side+[(x, -y) for x, y in side[::-1]]]); d.line([((cx+c[0]+u[0]*x*l)*S, (cy+c[1]+u[1]*x*l)*S) for x in (.15, .85)], fill=0, width=2*S)
        q([(s*x, y) for x, y in ((8, -40), (30, -58), (72, -92), (66, -58), (74, -30), (76, 4), (66, 40), (40, 66), (0, 84), (0, -30))])          # half the head with its ear
    for s in (1, -1): disc(s*32, -6, 29, 0); disc(s*32, -6, 23, 255); disc(s*32, -6, 13, 0); disc(s*27, -11, 4, 255); q([(s*x, y) for x, y in ((3, -30), (30, -46), (66, -66), (60, -44), (30, -34), (6, -14))], 0); [q([(s*x+s*dx, y+dy) for x, y in ((0, 0), (12, 0), (6, 10))], 0) for dx, dy in ((14, 40), (30, 36), (6, 56), (22, 54))]
    q([(-11, 8), (11, 8), (0, 40)], 0); q([(-7, 11), (7, 11), (0, 34)])
    m = m.resize(i.size, L).filter(ImageFilter.GaussianBlur(.6)); b = np.asarray(i).astype(np.float32).copy(); s = (np.asarray(m)/255.0)[..., None]; b[..., :3] = b[..., :3]*(1-s)+np.clip(b[..., :3]*np.array([1.55, 1.40, 1.6])+np.array([78, 62, 40]), 0, 255)*s; save(Image.fromarray(b.astype("uint8"), "RGBA"), "drape_druid")
def chip(): i = Image.open(os.path.join(RAW, "chip_castle_druid_4.png")).convert("RGBA"); i = i.resize((round(i.width*.80), round(i.height*.80)), L); save(outline(i, 2, 5, 3, .75), "chip_castle_druid")
if __name__ == "__main__":
    portrait(); save(outline(raw("hero_druid"), 2, 6, 4, .7), "druid"); drape()
    if os.path.exists(os.path.join(RAW, "chip_castle_druid_4.png")): chip()
