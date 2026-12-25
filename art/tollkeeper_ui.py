"""The Toll Keeper's pictures on the screen: portrait_tollkeeper, tollkeeper (beside the title), drape_tollkeeper and chip_castle_tollkeeper: the Marshal's frame, cloth and castle in slate, violet and tarnished silver.
  python art/tollkeeper_cut.py <painting>; python art/build.py ui.py --only=back; python art/tollkeeper_ui.py"""
from thane_ui import *
def ravenly(i, deep=1.0, silver=1.0):
    """everything blue becomes the violet of her hood, everything gold tarnished silver; stone, grass and wood stay"""
    a = np.asarray(i).astype(np.float32).copy(); r, g, b = a[..., 0], a[..., 1], a[..., 2]; k = np.clip(((b-np.maximum(r, g))/np.maximum(b, 1)-.22)/.14, 0, 1)[..., None]; v = b/255; hi = np.maximum(v-.62, 0)
    vio = np.stack([255*np.clip(v*.56+hi*.75, 0, 1), 255*np.clip(v*.36+hi*.95, 0, 1), 255*np.clip(v*.84+hi*.25, 0, 1)], -1)*deep
    top = np.maximum(r, g); warm = np.clip(((top-b)/np.maximum(top, 1)-.38)/.16, 0, 1)*np.clip((r-g)/np.maximum(r, 1)*20+.2, 0, 1)*np.clip((g/np.maximum(r, 1)-.52)/.10, 0, 1)*np.clip((r-120)/50, 0, 1); q = (warm*silver)[..., None]*(1-k); l = (r*.36+g*.50+b*.14)/255; sil = np.stack([255*np.clip(l*1.00, 0, 1), 255*np.clip(l*1.03, 0, 1), 255*np.clip(l*1.16, 0, 1)], -1)
    a[..., :3] = a[..., :3]*(1-k)+vio*k; a[..., :3] = a[..., :3]*(1-q)+sil*q; return Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA")
def portrait():          # as in thane_ui.py, behind her the cold light of her lantern
    t = shadow(ravenly(raw("back"))); W, H = t.size; up = 40; o = Image.new("RGBA", (W, H+up), 0); o.alpha_composite(t, (0, up)); k = 330; h = outline(raw("bust_tollkeeper").resize((k, k), L), 1.6, 5, 3, .7); cx, cy, r = W/2, up+H/2, 166-27-9
    hexa = lambda s: [((cx+r*s*math.cos(math.radians(60*i)))*4, (cy+r*s*math.sin(math.radians(60*i)))*4) for i in range(6)]; big = lambda: Image.new("L", (W*4, (H+up)*4), 0)
    y, x = np.mgrid[0:H+up, 0:W].astype(np.float32); g = np.zeros((H+up, W, 4), "uint8"); g[..., :3] = (176, 214, 255); g[..., 3] = (np.clip(1-np.hypot((x-cx+34)/135, (y-cy+16)/122), 0, 1)**.9*185).astype("uint8"); hx = big(); ImageDraw.Draw(hx).polygon(hexa(1.008), fill=255); gi = Image.fromarray(g, "RGBA"); gi.putalpha(ImageChops.multiply(gi.getchannel("A"), hx.resize(o.size, L))); o.alpha_composite(gi)
    lay = Image.new("RGBA", o.size, 0); lay.alpha_composite(h, (round(cx-k*.5), round(cy+15-k*.555))); m = big(); d = ImageDraw.Draw(m); d.polygon(hexa(1.0), fill=255); d.rectangle(((cx-72)*4, 0, (cx+72)*4, (cy-60)*4), fill=255); lay.putalpha(ImageChops.multiply(lay.getchannel("A"), m.resize(o.size, L))); o.alpha_composite(lay)
    ring = big(); d = ImageDraw.Draw(ring); d.rectangle((0, (cy-14)*4, W*4, (H+up)*4), fill=255); d.polygon(hexa(1.022), fill=0); f = Image.new("RGBA", o.size, 0); f.alpha_composite(t, (0, up)); f.putalpha(ImageChops.multiply(f.getchannel("A"), ring.resize(o.size, L))); o.alpha_composite(f); save(o, "portrait_tollkeeper")
def drape():
    """dark violet cloth between silver hems, on it a lantern"""
    i = Image.open(os.path.join(DST, "drape.png")).convert("RGBA"); a = np.asarray(i).astype(np.float32).copy(); y0, y1 = 82, 394; x0, x1 = 100, 424; plain = a[400:430, x0:x1].mean(0); k = np.clip(np.minimum(np.arange(y0, y1)-y0, y1-1-np.arange(y0, y1))/10, 0, 1)[:, None, None]
    top = a[70:80, x0:x1].mean(0); w = np.linspace(0, 1, y1-y0)[:, None, None]; a[y0:y1, x0:x1] = a[y0:y1, x0:x1]*(1-k)+(top*(1-w)+plain*w)*k; a[..., 3] = np.asarray(i)[..., 3]; i = ravenly(Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA"), .80)
    S = 4; m = Image.new("L", (i.width*S, i.height*S), 0); d = ImageDraw.Draw(m); cx, cy = 262, 238; q = lambda *p, f=255: d.polygon([((cx+x)*S, (cy+y)*S) for x, y in p], fill=f); e = lambda x, y, r, w=0, f=255: d.ellipse(((cx+x-r)*S, (cy+y-r)*S, (cx+x+r)*S, (cy+y+r)*S), **(dict(outline=f, width=w*S) if w else dict(fill=f)))
    e(0, 0, 146, 3); e(0, 0, 134, 7); e(0, -94, 15, 6); q((-14, -80), (14, -80), (20, -66), (62, -40), (62, -30), (-62, -30), (-62, -40), (-20, -66)); q((-52, -24), (52, -24), (38, 60), (-38, 60)); q((-48, 66), (48, 66), (48, 74), (12, 92), (0, 112), (-12, 92), (-48, 74))
    q((-40, -14), (40, -14), (29, 50), (-29, 50), f=0); q((0, -12), (15, 14), (17, 30), (9, 44), (0, 48), (-9, 44), (-17, 30), (-12, 16), (-4, 8))          # the panes, and in them the flame
    m = m.resize(i.size, L).filter(ImageFilter.GaussianBlur(.6)); b = np.asarray(i).astype(np.float32).copy(); s = (np.asarray(m)/255.0)[..., None]; b[..., :3] = b[..., :3]*(1-s)+np.clip(b[..., :3]*np.array([1.55, 1.75, 1.40])+np.array([28, 30, 34]), 0, 255)*s; save(Image.fromarray(b.astype("uint8"), "RGBA"), "drape_tollkeeper")
def chip():          # the picture of her castle: cut from its own model when tollkeeper.py --only=castle has made one, else the Marshal's in her colours
    p = os.path.join(RAW, "chip_castle_tollkeeper_4.png"); i = Image.open(p).convert("RGBA") if os.path.exists(p) else None          # without a rank: her castle at its grandest
    if i is None: save(ravenly(Image.open(os.path.join(DST, "chip_castle.png")).convert("RGBA"), .78), "chip_castle_tollkeeper")
    else: i = i.resize((round(i.width*.80), round(i.height*.80)), L); save(outline(i, 2, 5, 3, .75), "chip_castle_tollkeeper")
if __name__ == "__main__": portrait(); save(outline(raw("hero_tollkeeper"), 2, 6, 4, .7), "tollkeeper"); drape(); chip()
