"""The three large paintings with the Toll Keeper in them: arrival_, victory_ and defeat_tollkeeper.jpg in game/assets/art. The Marshal's paintings, his figure painted out, his blue dyed violet, she and her gargoyle (cut from the owner's painting) before them in the light of the place.
   python art/tollkeeper_cut.py <painting.jpg> --whole; python art/tollkeeper_ends.py"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, "..", "game", "assets", "art"); L = Image.LANCZOS; W, H = 1920, 1080
HER = Image.open(os.path.join(HERE, "..", "out", "whole_tollkeeper.png")).convert("RGBA")
f32 = lambda i: np.asarray(i).astype(np.float32); img = lambda a, m="RGB": Image.fromarray(np.clip(a, 0, 255).astype("uint8"), m)
def mask(polys, soft):
    """polygons in the coordinates of the picture at half its size"""
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    for p in polys: d.polygon([(x*2, y*2) for x, y in p], fill=255)
    return m.filter(ImageFilter.GaussianBlur(soft))
def fill(i, polys):
    """paints somebody out: the colours round about run together over the place where he stood"""
    hole = np.asarray(mask(polys, 0)) > 0; a = f32(i); w = np.where(hole, 0, 1).astype(np.float32); lv = [(a*w[..., None], w)]
    while min(lv[-1][1].shape) > 4: c, q = lv[-1]; h, v = q.shape[0]//2, q.shape[1]//2; lv.append((c[:h*2, :v*2].reshape(h, 2, v, 2, 3).sum((1, 3)), q[:h*2, :v*2].reshape(h, 2, v, 2).sum((1, 3))))
    up = lv[-1][0]/np.maximum(lv[-1][1], 1e-6)[..., None]
    for c, q in lv[-2::-1]:
        big = np.stack([np.asarray(Image.fromarray(up[..., k]).resize((q.shape[1], q.shape[0]), Image.BICUBIC)) for k in range(3)], -1); k = np.clip(q, 0, 1)[..., None]; up = c/np.maximum(q, 1e-6)[..., None]*k+big*(1-k)
    s = np.asarray(mask(polys, 3)).astype(np.float32)[..., None]/255; return img(a*(1-s)+up*s) if s.max() else i
def weave(i, polys, out, box, small=3, P=3, rounds=3, seed=4):
    """after fill: the blurred place gets the grain of the picture round about. Small patches of the neighbourhood (box, in half coordinates) are laid together, nothing from out (where he stood), first at a small size, then finer (PatchMatch)"""
    R = np.random.default_rng(seed); x0, y0, x1, y1 = [v*2 for v in box]; full = i.crop((x0, y0, x1, y1)); hm = Image.fromarray(((np.asarray(mask(polys, 0)) > 0)*255).astype("uint8")).crop((x0, y0, x1, y1)); no = Image.fromarray(((np.asarray(mask(out, 0)) > 0)*255).astype("uint8")).crop((x0, y0, x1, y1)); cur = None
    for lv in range(small, -1, -1):
        w, h = full.width >> lv, full.height >> lv; a = f32(full.resize((w, h), L)); hole = np.asarray(hm.resize((w, h), Image.BOX)) > 0
        c = a.copy() if cur is None else np.where(hole[..., None], f32(img(cur).resize((w, h), Image.BICUBIC)), a); big = np.asarray(Image.fromarray(hole).convert("L").filter(ImageFilter.MaxFilter(2*P+1))) > 0          # patches that touch the hole
        ok = ~big & ~(np.asarray(no.resize((w, h), Image.BOX).filter(ImageFilter.MaxFilter(2*P+1))) > 0); ok[:P] = ok[-P:] = False; ok[:, :P] = ok[:, -P:] = False; sy, sx = np.nonzero(ok); ty, tx = np.nonzero(big); keep = (ty >= P) & (ty < h-P) & (tx >= P) & (tx < w-P); ty, tx = ty[keep], tx[keep]; oy, ox = np.mgrid[-P:P+1, -P:P+1]; oy, ox = oy.ravel(), ox.ravel()
        idx = -np.ones((h, w), int); idx[ty, tx] = np.arange(len(ty))
        if cur is None: q = R.integers(0, len(sy), len(ty)); my, mx = sy[q], sx[q]
        else: py, px = np.clip(ty//2, 0, near.shape[0]-1), np.clip(tx//2, 0, near.shape[1]-1); my, mx = near[py, px, 0]*2+ty%2, near[py, px, 1]*2+tx%2
        def good(y, x): y, x = np.clip(y, P, h-P-1), np.clip(x, P, w-P-1); return y, x, ok[y, x]
        q = R.integers(0, len(sy), len(ty)); y, x, g = good(my, mx); my, mx = np.where(g, y, sy[q]), np.where(g, x, sx[q])
        def cost(y, x, sel): return ((c[ty[sel, None]+oy, tx[sel, None]+ox]-a[y[:, None]+oy, x[:, None]+ox])**2).sum((1, 2)) + ((y-ty[sel])**2+(x-tx[sel])**2)*.6
        all_ = np.arange(len(ty))
        for r in range(rounds if lv else 1):
            best = cost(my, mx, all_)
            for k in range(2 if lv else 0):          # the finest size takes over what the others found
                for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                    n = idx[np.clip(ty+dy, 0, h-1), np.clip(tx+dx, 0, w-1)]; y, x, g = good(np.where(n >= 0, my[n]-dy, my), np.where(n >= 0, mx[n]-dx, mx)); g = np.nonzero(g & (n >= 0))[0]; d = cost(y[g], x[g], g); b = d < best[g]; g2 = g[b]; my[g2], mx[g2], best[g2] = y[g2], x[g2], d[b]
                s_ = max(h, w)
                while s_ > 1: y, x, g = good(my+R.integers(-s_, s_+1, len(ty)), mx+R.integers(-s_, s_+1, len(ty))); g = np.nonzero(g)[0]; d = cost(y[g], x[g], g); b = d < best[g]; g2 = g[b]; my[g2], mx[g2], best[g2] = y[g2], x[g2], d[b]; s_ //= 3
            su, wt = np.zeros_like(c), np.zeros((h, w)); e = np.exp(-best/(2*(best.mean()*.35+1e-6)))+1e-9
            for dy, dx in zip(oy, ox): np.add.at(su, (ty+dy, tx+dx), a[my+dy, mx+dx]*e[:, None]); np.add.at(wt, (ty+dy, tx+dx), e)
            c = np.where((hole & (wt > 0))[..., None], su/np.maximum(wt, 1e-12)[..., None], a)
        near = np.zeros((h, w, 2), int); near[..., 0], near[..., 1] = np.mgrid[0:h, 0:w]; near[ty, tx, 0], near[ty, tx, 1] = my, mx; cur = c
    s = f32(hm.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.5)))[..., None]/255; o = i.copy(); o.paste(img(f32(full)*(1-s)+cur*s), (x0, y0)); return o
def dye(i, polys, deep=1.0):
    """in these places blue cloth and blue roofs become the violet of her hood"""
    a = f32(i); r, g, b = a[..., 0], a[..., 1], a[..., 2]; k = np.clip(((b-np.maximum(r, g))/np.maximum(b, 1)-.26)/.12, 0, 1)*np.asarray(mask(polys, 4)).astype(np.float32)/255; v = b/255; hi = np.maximum(v-.62, 0)
    q = np.stack([255*np.clip(v*.62+hi*.7, 0, 1), 255*np.clip(v*.34+hi*.9, 0, 1), 255*np.clip(v*.86+hi*.2, 0, 1)], -1)*deep; return img(a*(1-k[..., None])+q*k[..., None])
def stand(i, at, k, flip=False, tone=(1, 1, 1), lift=0, veil=None, low=1.0, glow=None, shade=60):
    """sets her into the picture; tone = the light of the place, veil = its air before her feet, glow = the halo of her lantern"""
    h = HER.resize((round(HER.width*k), round(HER.height*k)), L); lamp = ((206 if not flip else HER.width-206)*k+at[0], 545*k+at[1])
    if flip: h = h.transpose(Image.FLIP_LEFT_RIGHT)
    a = f32(h); yy, xx = np.mgrid[0:h.height, 0:h.width].astype(np.float32); near = np.clip(1-np.hypot(xx+at[0]-lamp[0], (yy+at[1]-lamp[1])*.8)/(150*k*2.2), 0, 1)[..., None]          # the lantern keeps its own light
    own = np.clip(near*1.6, 0, 1); a[..., :3] = (a[..., :3]*np.array(tone)+lift)*(1-own)+a[..., :3]*own
    if veil: t = np.clip((yy/h.height-low)/(1-low+1e-6), 0, 1)[..., None]**1.3*.85; a[..., :3] = a[..., :3]*(1-t)+np.array(veil)*t
    h = img(a, "RGBA"); o = i.convert("RGBA"); s = Image.new("RGBA", o.size, (10, 8, 26, 0)); sh = Image.new("L", o.size, 0); sh.paste(h.getchannel("A"), at); s.putalpha(sh.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v*shade/255))); o.alpha_composite(s)
    if glow:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); q = np.clip(1-np.hypot(x-lamp[0], y-lamp[1])/glow[0], 0, 1)[..., None]**2.2; b = f32(o.convert("RGB")); o = img(255-(255-b)*(1-q*glow[1]*np.array((150, 205, 255))/255)).convert("RGBA")
    lay = Image.new("RGBA", o.size, 0); lay.paste(h, at); o.alpha_composite(lay); return o.convert("RGB")
def save(i, n): i.save(os.path.join(ART, n+".jpg"), quality=88, optimize=True); print("OK", n)
def victory():
    i = Image.open(os.path.join(ART, "victory.jpg")).convert("RGB"); i = dye(i, [[(0,140),(190,120),(190,215),(0,220)], [(0,215),(215,215),(215,350),(320,360),(320,540),(0,540)], [(470,50),(640,50),(640,256),(470,256)]])
    him = [[(198,235),(238,190),(262,145),(300,142),(330,170),(352,140),(355,90),(388,24),(406,28),(402,110),(384,170),(362,250),(345,285),(360,362),(320,372),(255,346),(200,330)]]; i = weave(fill(i, him), [[(296,140),(330,170),(352,140),(355,90),(388,24),(406,28),(402,110),(384,170),(362,250),(345,285),(352,350),(296,350)]], him, (180, 10, 520, 400)); save(stand(i, (-20, 130), .54, True, (1.10, 1.0, .92), 6, glow=(190, .55)), "victory_tollkeeper")
def defeat():
    i = Image.open(os.path.join(ART, "defeat.jpg")).convert("RGB"); i = dye(i, [[(220,96),(250,98),(251,168),(236,176),(222,164)], [(395,170),(535,170),(535,285),(395,285)], [(20,215),(215,215),(215,440),(20,440)]], .95)
    him = [[(200,420),(236,300),(250,215),(250,110),(270,105),(300,190),(320,178),(360,180),(385,230),(430,262),(505,390),(505,425),(415,440),(412,505),(375,522),(300,528),(235,512)]]; i = weave(fill(i, him), [[(200,420),(236,300),(250,215),(250,110),(270,105),(300,190),(330,200),(330,330),(300,528),(235,512)]], him, (40, 90, 640, 540)); save(stand(i, (300, 128), .50, False, (.62, .66, .92), 4, (54, 50, 92), .80, (430, .85), 110), "defeat_tollkeeper")
def arrival():
    i = Image.open(os.path.join(ART, "arrival.jpg")).convert("RGB"); i = dye(i, [[(330,360),(560,350),(560,490),(330,490)]])
    i = fill(i, [[(452,480),(462,400),(480,360),(505,310),(520,315),(520,400),(516,488)]]); save(stand(i, (690, 372), .36, False, (.80, .70, .78), 0, (26, 20, 44), .62, (260, .75), 90), "arrival_tollkeeper")
for n in sys.argv[1:] or ("victory", "defeat", "arrival"): globals()[n]()
