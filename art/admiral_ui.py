"""The Tide Admiral's pictures on the screen: portrait_admiral, admiral (beside the title), drape_admiral and chip_castle_admiral (his castle at its grandest): the Marshal's frame and cloth in the green of the sea and in silver.
  python art/build.py ui.py --only=back; python art/build.py admiral.py --faces; python art/admiral_ui.py
The portrait is cut from the owner's painting (art/admiral_cut.py makes art/painted/bust_admiral.png), the title figure is drawn from his model; without the cut the portrait is, too."""
from thane_ui import *
def tidal(i, deep=1.0, silver=.85):
    """everything blue becomes the green-blue of deep water, everything gold pale silver; stone, grass and wood stay"""
    a = np.asarray(i).astype(np.float32).copy(); r, g, b = a[..., 0], a[..., 1], a[..., 2]; k = np.clip(((b-np.maximum(r, g))/np.maximum(b, 1)-.22)/.14, 0, 1)[..., None]; v = b/255; hi = np.maximum(v-.62, 0)
    sea = np.stack([255*np.clip(v*.10+hi*1.1, 0, 1), 255*np.clip(v*.66+hi*.55, 0, 1), 255*np.clip(v*.70+hi*.50, 0, 1)], -1)*deep
    top = np.maximum(r, g); warm = np.clip(((top-b)/np.maximum(top, 1)-.38)/.16, 0, 1)*np.clip((r-g)/np.maximum(r, 1)*20+.2, 0, 1)*np.clip((g/np.maximum(r, 1)-.52)/.10, 0, 1)*np.clip((r-120)/50, 0, 1); q = (warm*silver)[..., None]*(1-k); l = (r*.36+g*.50+b*.14)/255; sil = np.stack([255*np.clip(l*1.00, 0, 1), 255*np.clip(l*1.07, 0, 1), 255*np.clip(l*1.10, 0, 1)], -1)
    a[..., :3] = a[..., :3]*(1-k)+sea*k; a[..., :3] = a[..., :3]*(1-q)+sil*q; return Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA")
def brushed(i, r=4, ink=.55):
    """a render that sits beside paintings: small dabs of one colour with firm edges between them (Kuwahara), and thin ink where the forms meet"""
    a = np.asarray(i).astype(np.float32)/255; al = a[..., 3:]; c = a[..., :3]*al; H, W = al.shape[:2]
    def box(x, dy, dx):          # mean over the quarter window beside each dot
        s = np.cumsum(np.cumsum(np.pad(x, ((r+1, r), (r+1, r), (0, 0)), mode="edge"), 0, dtype=np.float64), 1, dtype=np.float64); y0, x0 = (0 if dy < 0 else r), (0 if dx < 0 else r); n = r+1
        return ((s[y0+n:y0+n+H, x0+n:x0+n+W]-s[y0:y0+H, x0+n:x0+n+W]-s[y0+n:y0+n+H, x0:x0+W]+s[y0:y0+H, x0:x0+W])/n**2).astype(np.float32)
    M, S = [], []
    for dy in (-1, 1):
        for dx in (-1, 1): m = box(c, dy, dx); M.append(m); S.append((box(c*c, dy, dx)-m*m).sum(-1))
    S = np.stack(S, -1); w = 1/(S+2e-5)**4; w /= w.sum(-1, keepdims=True); o = sum(M[k]*w[..., k:k+1] for k in range(4))
    l = Image.fromarray((np.clip(o.mean(-1), 0, 1)*255).astype("uint8")); near, far = (np.asarray(l.filter(ImageFilter.GaussianBlur(s))).astype(np.float32)/255 for s in (1.2, 5)); o *= 1-ink*np.clip((far-near)*3.2-.05, 0, 1)[..., None]
    o = np.clip(o/np.maximum(al, 1e-3), 0, 1); g = o.mean(-1, keepdims=True); o = np.clip(g+(o-g)*1.12, 0, 1); o = np.clip(o+(o-.5)*.10, 0, 1)          # a little deeper, as the others are
    return Image.fromarray((np.concatenate([o, al], -1)*255).astype("uint8"), "RGBA")
def mine(n):
    i = raw(n); return i if os.path.exists(os.path.join(PAINT, n+".png")) else brushed(i)
def portrait():          # as in tollkeeper_ui.py, behind him the light over the water
    t = shadow(tidal(raw("back"))); W, H = t.size; up = 40; o = Image.new("RGBA", (W, H+up), 0); o.alpha_composite(t, (0, up)); k = 322; h = outline(mine("bust_admiral").resize((k, k), L), 1.6, 5, 3, .7); cx, cy, r = W/2, up+H/2, 166-27-9
    hexa = lambda s: [((cx+r*s*math.cos(math.radians(60*i)))*4, (cy+r*s*math.sin(math.radians(60*i)))*4) for i in range(6)]; big = lambda: Image.new("L", (W*4, (H+up)*4), 0)
    y, x = np.mgrid[0:H+up, 0:W].astype(np.float32); g = np.zeros((H+up, W, 4), "uint8"); g[..., :3] = (255, 214, 150); g[..., 3] = (np.clip(1-np.hypot((x-cx+30)/135, (y-cy+20)/122), 0, 1)**1.0*150).astype("uint8"); hx = big(); ImageDraw.Draw(hx).polygon(hexa(1.008), fill=255); gi = Image.fromarray(g, "RGBA"); gi.putalpha(ImageChops.multiply(gi.getchannel("A"), hx.resize(o.size, L))); o.alpha_composite(gi)
    lay = Image.new("RGBA", o.size, 0); lay.alpha_composite(h, (round(cx-k*.5), round(cy+15-k*.555))); m = big(); d = ImageDraw.Draw(m); d.polygon(hexa(1.0), fill=255); d.rectangle(((cx-72)*4, 0, (cx+72)*4, (cy-60)*4), fill=255); lay.putalpha(ImageChops.multiply(lay.getchannel("A"), m.resize(o.size, L))); o.alpha_composite(lay)
    ring = big(); d = ImageDraw.Draw(ring); d.rectangle((0, (cy-14)*4, W*4, (H+up)*4), fill=255); d.polygon(hexa(1.022), fill=0); f = Image.new("RGBA", o.size, 0); f.alpha_composite(t, (0, up)); f.putalpha(ImageChops.multiply(f.getchannel("A"), ring.resize(o.size, L))); o.alpha_composite(f); save(o, "portrait_admiral")
def drape():
    """deep green-blue cloth between silver hems, on it his ray, seen from above"""
    i = Image.open(os.path.join(DST, "drape.png")).convert("RGBA"); a = np.asarray(i).astype(np.float32).copy(); y0, y1 = 82, 394; x0, x1 = 100, 424; plain = a[400:430, x0:x1].mean(0); k = np.clip(np.minimum(np.arange(y0, y1)-y0, y1-1-np.arange(y0, y1))/10, 0, 1)[:, None, None]
    top = a[70:80, x0:x1].mean(0); w = np.linspace(0, 1, y1-y0)[:, None, None]; a[y0:y1, x0:x1] = a[y0:y1, x0:x1]*(1-k)+(top*(1-w)+plain*w)*k; a[..., 3] = np.asarray(i)[..., 3]; i = tidal(Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA"), .80)
    S = 4; m = Image.new("L", (i.width*S, i.height*S), 0); d = ImageDraw.Draw(m); cx, cy = 262, 238; q = lambda P, f=255: d.polygon([((cx+x)*S, (cy+y)*S) for x, y in P], fill=f)
    for r, w_ in ((146, 3), (134, 7)): d.ellipse(((cx-r)*S, (cy-r)*S, (cx+r)*S, (cy+r)*S), outline=255, width=w_*S)
    def curve(P, n=10):
        P = [P[0]]+list(P)+[P[-1]]; o = []
        for a_, b, c, e in zip(P, P[1:], P[2:], P[3:]):
            for j in range(n): u = j/n; o.append(tuple(.5*(2*b[z]+(c[z]-a_[z])*u+(2*a_[z]-5*b[z]+4*c[z]-e[z])*u*u+(3*b[z]-a_[z]-3*c[z]+e[z])*u**3) for z in (0, 1)))
        return o+[P[-1]]
    half = curve([(0,-52),(18,-52),(30,-44),(58,-28),(92,2),(112,40)])+curve([(112,40),(84,26),(54,26),(28,38),(9,52),(5,66)]); q(half+[(-x, y) for x, y in half[::-1]])          # wings
    for s in (1,-1): q([(s*x, y) for x, y in curve([(14,-46),(17,-70),(26,-82),(33,-74),(28,-62),(32,-42)])]); q([(s*x, y) for x, y in curve([(26,-14),(46,-12),(66,4),(46,4),(26,-14)])], 0)
    q([(-5,60),(5,60),(3,92),(8,112),(20,120),(6,120),(-3,108)])
    m = m.resize(i.size, L).filter(ImageFilter.GaussianBlur(.6)); b = np.asarray(i).astype(np.float32).copy(); s = (np.asarray(m)/255.0)[..., None]; b[..., :3] = b[..., :3]*(1-s)+np.clip(b[..., :3]*np.array([1.6, 1.45, 1.45])+np.array([70, 42, 42]), 0, 255)*s; save(Image.fromarray(b.astype("uint8"), "RGBA"), "drape_admiral")
def chip():          # without a rank: his castle at its grandest, from the raw picture art/ui.py made
    i = Image.open(os.path.join(RAW, "chip_castle_admiral_4.png")).convert("RGBA"); i = i.resize((round(i.width*.80), round(i.height*.80)), L); save(outline(i, 2, 5, 3, .75), "chip_castle_admiral")
if __name__ == "__main__":
    portrait(); save(outline(mine("hero_admiral").resize((1000, 1000), L), 2, 6, 4, .7), "admiral"); drape()
    if os.path.exists(os.path.join(RAW, "chip_castle_admiral_4.png")): chip()
