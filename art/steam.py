"""The pictures for Steam's library, the icon and the opening picture, out of the paintings in art/painted/steam.
    python art/steam.py            everything: deck/art/*.png, game/icon.png, game/icon.ico, game/assets/art/splash.png, and out/library.png to look at it as Steam shows it
    python art/steam.py logo       the same, and the words anew (they are kept in out/steam_words.png, for they take a minute)
The letters are made here, not painted by Gemini: every point of a letter knows how far it is from the edge, so each stroke gets a sharp ridge in its middle like letters cut in metal; then light from the upper left."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cut
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE)
P = "art/painted/steam/"; D = "deck/art/"; NIGHT = (18, 23, 43)          # the ground of the game before anything is drawn: project.godot, boot_splash/bg_color

# ---------------------------------------------------------------- letters
def far(m, r):
    """How far each point of the mask is from its edge, true circles, up to r points."""
    big = r + 2.0; g = np.where(m, big, 0.0).astype(np.float32); h, w = m.shape
    for y in range(1, h): g[y] = np.minimum(g[y], g[y-1]+1)
    for y in range(h-2, -1, -1): g[y] = np.minimum(g[y], g[y+1]+1)
    q = np.minimum(g, big)**2; o = q.copy()
    for d in range(1, r+2):
        o[:, d:] = np.minimum(o[:, d:], q[:, :-d]+d*d); o[:, :-d] = np.minimum(o[:, :-d], q[:, d:]+d*d)
    return np.sqrt(o)
def fblur(a, r):
    """A soft blur in full depth (Pillow only blurs bytes): three box runs."""
    n = max(1, int(round(r*1.0))); a = a.astype(np.float32)
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.concatenate([np.repeat(np.take(a, [0], ax), n+1, ax), a, np.repeat(np.take(a, [-1], ax), n, ax)], ax), ax, dtype=np.float64)
            l = a.shape[ax]; a = ((np.take(c, range(2*n+1, 2*n+1+l), ax)-np.take(c, range(0, l), ax))/(2*n+1)).astype(np.float32)
    return a
def ramp(t, stops):
    t = np.clip(t, 0, 1); xs = [s[0] for s in stops]; return np.dstack([np.interp(t, xs, [s[1][j] for s in stops]) for j in range(3)])
GOLD = [(0, (92, 42, 14)), (.22, (164, 90, 22)), (.45, (226, 150, 36)), (.66, (252, 200, 72)), (.84, (255, 234, 146)), (1, (255, 252, 226))]
STONE = [(0, (78, 78, 116)), (.3, (138, 138, 172)), (.55, (204, 202, 214)), (.78, (240, 235, 226)), (1, (255, 252, 244))]
def lit(h, steep):
    gy, gx = np.gradient(h); n = np.sqrt((gx*steep)**2+(gy*steep)**2+1); return (gx*steep*.50+gy*steep*.68+.54)/n          # light from the upper left; the picture's y runs down
def words(lines, cap, gap, spread, S=3):
    """lines: [(text, cap height as a share of cap)]. Returns the picture (premade large, S times) with the letters centred under each other."""
    F = lambda px: (lambda f: (f.set_variation_by_axes([900]), f)[1])(ImageFont.truetype("game/assets/fonts/Alegreya.ttf", px))
    rows = []
    for t, k in lines:
        want = cap*k*S; f = F(1000); b = f.getbbox("H", anchor="ls"); f = F(round(1000*want/-b[1])); sp = want*spread; x = 0; place = []
        for i, ch in enumerate(t):
            if i: x += f.getlength(t[i-1:i+1])-f.getlength(t[i])+sp          # with the font's own kerning
            place.append((ch, x))
        l = f.getbbox(t[0], anchor="ls")[0]; r = x+f.getbbox(t[-1], anchor="ls")[2]; rows.append((f, place, l, r, want))
    pad = int(cap*S*.34); W = int(max(r-l for _, _, l, r, _ in rows))+2*pad; H = int(sum(w for *_, w in rows)+gap*cap*S*(len(rows)-1))+2*pad
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); y = pad
    for f, place, l, r, want in rows:
        y += want
        for ch, x in place: d.text(((W-(r-l))/2-l+x, y), ch, 255, f, anchor="ls")
        y += gap*cap*S
    top = np.zeros((H, 1), bool); top[:int(pad+rows[0][4]+gap*cap*S*.5)] = True          # the first line is gold, the second pale stone
    m = np.asarray(m) > 127; u = cap*S/100.0          # u: one hundredth of the large letters' height
    inn = far(m, int(17*u)); out = far(~m, int(17*u)); up = np.linspace(1, 0, H)[:, None]; soft = lambda v: np.clip(v+.5, 0, 1)[..., None]; ys = np.arange(H)[:, None]; own = np.zeros((H, 1)); y = pad
    for *_, want in rows: own = np.where((ys >= y-2*u) & (ys <= y+want+2*u), 1-(ys-y)/want, own); y += want+gap*cap*S          # 1 at the head of each line, 0 at its foot
    ridge = fblur(np.minimum(inn, 14*u), max(1, .55*u)); g = lit(ridge, .90); t = .13+.73*np.clip(g, 0, 1)+.18*(own-.45)
    face = np.where(top[..., None], ramp(t, GOLD), ramp(t, STONE)); hi = lit(fblur(np.minimum(inn, 3*u), 1), .95); edge = np.clip(1.6-inn/(1.1*u), 0, 1)[..., None]
    face = np.where((hi > .55)[..., None], face*(1-.7*edge)+np.array((255, 252, 232))*.7*edge, face*(1-.35*edge)+np.where(top[..., None], np.array((96, 40, 12)), np.array((70, 64, 96)))*.35*edge)
    b, c, e, r = 7.4*u, 9.9*u, 13.6*u, 11.0*u          # field of deep blue, thin line of gold round all of it, dark outline; r: how round the hollows between the letters become
    big = far(~m, int(b+r)+2) < b+r; full = far(big, int(r)+2) > r; f = Image.fromarray((full*255).astype("uint8")).convert("L"); ImageDraw.floodfill(f, (0, 0), 128); full = np.asarray(f) != 128          # the holes in the letters and between them are filled with the field
    away = far(~full, int(8*u)); s = lit(np.clip(np.minimum(away, c-b-away), 0, 1.3*u), .8); line = ramp(.42+.5*np.clip(s, 0, 1)+.12*(up-.5), GOLD)
    blue = np.array((22, 34, 92))*(.55+.75*up[..., None]); deep = np.exp(-(np.maximum(out, 0)/(2.4*u))**2)[..., None]; blue = blue*(1-.75*deep)+np.array((8, 9, 30))*.75*deep          # darker close to the letters, as if they stood above it
    ink = np.array((12, 11, 30), np.float32); rgb = np.where(full[..., None], blue, ink+0*blue); k = soft(np.minimum(away, c-b-away)); rgb = np.where(full[..., None], rgb, rgb*(1-k)+line*k); rgb = np.where(m[..., None], face, rgb)
    al = np.clip(e-b-away+.5, 0, 1); al = np.where(full, 1, al); return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al*255]).astype("uint8"), "RGBA")

def small(i, size):
    """Shrinks with the alpha multiplied in, in linear light, so that thin bright lines stay."""
    f = np.asarray(i.convert("RGBA")).astype(np.float32)/255; f[..., :3] = f[..., :3]**2.2*f[..., 3:]
    q = np.dstack([np.asarray(Image.fromarray(f[..., j]).resize(size, Image.LANCZOS)) for j in range(4)]); q = np.clip(q, 0, 1); a = q[..., 3:]
    q[..., :3] = np.where(a > .002, np.clip(q[..., :3]/np.maximum(a, .002), 0, 1)**(1/2.2), 0); return Image.fromarray((q*255+.5).astype("uint8"), "RGBA")
def fit(i, w=0, h=0): k = min(x for x in [w/i.width if w else 9, h/i.height if h else 9]); return small(i, (round(i.width*k), round(i.height*k)))
def shadow(i, blur_, strength, dy=0, col=(6, 8, 22)):
    """The same picture on a soft dark cloud, so it stands off from any painting behind it."""
    p = int(blur_*2.6)+abs(dy); W = Image.new("RGBA", (i.width+2*p, i.height+2*p), col+(0,)); a = Image.new("L", W.size, 0); a.paste(i.getchannel("A"), (p, p+dy)); a = a.filter(ImageFilter.GaussianBlur(blur_)).point(lambda v: min(255, int(v*strength))); W.putalpha(a); W.alpha_composite(i, (p, p)); return W
def put(base, i, cx, cy): base.alpha_composite(i, (round(cx-i.width/2), round(cy-i.height/2)))

# ---------------------------------------------------------------- the sign
def sign(star=1.0):
    """The hexagon of stone with the Marshal's star, cut out; star: how much larger the star is than painted."""
    i = cut.cut(P+"icon.jpg", 0, None, "magenta")
    if star != 1:
        a = np.asarray(i).astype(np.float32); field = np.median(a[640:760, 250:330, :3].reshape(-1, 3), 0); w, h = i.size; yy, xx = np.mgrid[0:h, 0:w]; near = (np.abs(xx-512) < 299) & (np.abs(yy-515) < 341-np.abs(xx-512)*.577)          # the blue field inside the golden line
        m = np.where(near, np.clip((np.abs(a[..., :3]-field).max(-1)-26)/34, 0, 1), 0); m = Image.fromarray((m*255).astype("uint8")); hole = ImageChops.multiply(m.filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(3)), Image.fromarray((near*255).astype("uint8"))); flat = Image.new("RGBA", i.size, tuple(int(v) for v in field)+(255,))
        base = Image.composite(flat, i, hole); s = i.copy(); s.putalpha(m); k = (round(w*star), round(h*star)); s = small(s, k); rim = s.getchannel("A").filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1.5)); dark = Image.new("RGBA", k, (12, 14, 34, 0)); dark.putalpha(rim); s = Image.alpha_composite(dark, s); base.alpha_composite(s.crop((round(512*star-512), round(513*star-513), round(512*star-512)+w, round(513*star-513)+h))); i = base
    return i.crop(i.getbbox())
def tiny(n):
    """For 16, 20, 24 and 32 points the sign is drawn anew with fewer and thicker parts: dark edge, stone, blue, star."""
    S = 32; u = n*S/32.0; i = Image.new("RGBA", (n*S, n*S), (0, 0, 0, 0)); d = ImageDraw.Draw(i); c = n*S/2; hx = lambda r: [(c+r*u*np.sin(k*np.pi/3), c-r*u*np.cos(k*np.pi/3)) for k in range(6)]
    d.polygon(hx(16), fill=(14, 12, 30, 255)); d.polygon(hx(14.6), fill=(214, 206, 194, 255)); h = hx(14.6); d.polygon([h[0], h[1], (c, c)], fill=(236, 230, 218, 255)); d.polygon([h[5], h[0], (c, c)], fill=(250, 246, 234, 255)); d.polygon([h[2], h[3], (c, c)], fill=(150, 142, 152, 255)); d.polygon([h[3], h[4], (c, c)], fill=(178, 170, 170, 255)); d.polygon([h[1], h[2], (c, c)], fill=(192, 184, 182, 255))
    d.line([h[5], h[0], h[1]], fill=(92, 158, 40, 255), width=round(1.9*u)); d.polygon(hx(11.9), fill=(15, 28, 66, 255))
    def star(L, w, q, cols):          # long points up and down, shorter ones to the sides; two colours on each point
        tips = [(0, -L), (w, 0), (0, L), (-w, 0)]; ins = [(q, -q), (q, q), (-q, q), (-q, -q)]
        for k in range(4):
            for side in (0, 1): d.polygon([(c, c), (c+tips[k][0]*u, c+tips[k][1]*u), (c+ins[(k-1+side) % 4][0]*u, c+ins[(k-1+side) % 4][1]*u)], fill=cols[k*2+side])
    if n <= 20: a, b_ = (255, 232, 140, 255), (244, 178, 60, 255); star(12.2, 10.4, 4.6, [a, b_, a, b_, b_, a, b_, a]); r = 3.4*u; d.polygon([(c, c-r*1.35), (c+r, c), (c, c+r*1.35), (c-r, c)], fill=(52, 116, 244, 255)); return small(i, (n, n))          # so small only a golden star with a blue heart is left
    g1, g2 = (255, 214, 96, 255), (222, 150, 44, 255); star(12.6, 10.6, 3.9, [g1, g2, g1, g2, g2, g1, g2, g1]); l, m_, k_ = (150, 218, 255, 255), (70, 140, 246, 255), (34, 78, 206, 255); star(9.4, 7.6, 2.5, [l, m_, m_, k_, k_, m_, m_, l]); r = 1.5*u; d.ellipse([c-r, c-r, c+r, c+r], fill=(255, 255, 255, 255))
    return small(i, (n, n))
def square(i, n, room=1.0): q = Image.new("RGBA", (n, n), (0, 0, 0, 0)); s = fit(i, n*room, n*room); put(q, s, n/2, n/2); return q
def icon(n):
    if n <= 32: return tiny(n)
    q = square(sign(1.07 if n > 64 else 1.17), n); return q.filter(ImageFilter.UnsharpMask(.7, 60 if n > 64 else 90, 0))

# ---------------------------------------------------------------- the pictures
def the_words(new=False):
    p = "out/steam_words.png"
    if new or not os.path.exists(p): os.makedirs("out", exist_ok=True); words([("HEX", 1.0), ("DEFENSE", .80)], 200, .20, .06).save(p)
    i = Image.open(p); return i.crop(i.getbbox())
def painting(name, box, size):
    """box: left, top, width in parts of the painting; the height follows from the wanted size."""
    i = Image.open(P+name).convert("RGB"); w = box[2]*i.width; h = w*size[1]/size[0]; x, y = box[0]*i.width, box[1]*i.height; return i.crop((round(x), round(y), round(x+w), round(y+h))).resize(size, Image.LANCZOS)
def dusk(i, top, bottom, col=(8, 10, 26), most=1.0):
    """Lets the picture sink into dark from the line top to the line bottom."""
    y = np.clip((np.arange(i.height)-top)/(bottom-top), 0, 1); y = y*y*(3-2*y)*most*255; m = Image.fromarray(np.repeat(y[:, None], i.width, 1).astype("uint8")); return Image.composite(Image.new("RGB", i.size, col), i, m)
def glow(i, cx, cy, rx, ry, col, most):
    yy, xx = np.mgrid[0:i.height, 0:i.width]; m = np.clip(1-((xx-cx)/rx)**2-((yy-cy)/ry)**2, 0, 1); return Image.composite(Image.new("RGB", i.size, col), i, Image.fromarray((m*most*255).astype("uint8")))
def capsule(n=1):
    i = painting("capsule.jpg", (0, .012, 1), (600*n, 900*n)); i = dusk(i, 660*n, 850*n, most=.92).convert("RGBA"); w = shadow(fit(the_words(), w=530*n), 9*n, 1.5); put(i, w, 300*n, 784*n); return i.convert("RGB")
def header(n=1):
    i = painting("header.jpg", (0, .024, 1), (920*n, 430*n)); i = glow(i, 650*n, 350*n, 330*n, 170*n, (10, 14, 38), .8).convert("RGBA"); w = shadow(fit(the_words(), w=430*n), 8*n, 1.5); put(i, w, 648*n, 322*n); return i.convert("RGB")
def hero(): return painting("hero.jpg", (0, .142, .9975), (3840, 1240))          # without the last points at the right, where two paintings meet
def logo(w=1280):
    """The sign at the left, the words before it; nothing round it but its own soft shadow."""
    t = the_words(); W, H = 1280*2, 560*2; q = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s = shadow(fit(sign(1.07), h=1010), 14, 1.2, 6); put(q, s, 480, H/2); k = shadow(fit(t, w=1720), 14, 1.3, 6); put(q, k, 1640, H/2+20); return fit(q.crop(q.getbbox()), w=w)
def roomy(i, h=720):
    """The lettering at the foot of a higher empty picture. Steam gives it half of the page's width and height at the lower left; without the room above it would grow over the knights."""
    q = Image.new("RGBA", (i.width, h), (0, 0, 0, 0)); q.paste(i, (0, h-i.height)); return q
def splash(): return fit(logo(1280), w=760)
def library():
    """All of it as Steam lays it out on the Deck: the game's page above, the shelf below, the small signs."""
    W = Image.new("RGB", (1280, 1560), (23, 26, 33)); d = ImageDraw.Draw(W); f = ImageFont.truetype("game/assets/fonts/FiraSans-Bold.ttf", 18); h = Image.open(D+"hero.png").convert("RGB").resize((1280, 413), Image.LANCZOS); W.paste(h, (0, 0)); whole = Image.open(D+"logo.png"); l = fit(whole, 640, 206); W.paste(l, (36, 413-l.height-26), l); whole = whole.crop(whole.getbbox())          # as Steam lays it when nobody has moved it: in half the width and half the height, at the lower left
    d.rounded_rectangle([36, 436, 236, 484], 3, (76, 160, 60)); d.text((100, 448), "Play", (255, 255, 255), f); c = Image.open(D+"capsule.png"); hd = Image.open(D+"header.png"); y = 520
    W.paste(hd.resize((460, 215), Image.LANCZOS), (36, y)); x = 520
    for n in (200, 133, 100): W.paste(c.resize((n, n*3//2), Image.LANCZOS), (x, y)); x += n+16
    for k, ground in enumerate(((23, 26, 33), (226, 230, 238))):
        yy = y+330+k*150; W.paste(Image.new("RGB", (1208, 140), ground), (36, yy)); x = 50
        for n in (128, 64, 48, 32, 24, 16): s = icon(n); W.paste(s, (x, yy+70-n//2), s); x += n+18
        s = fit(whole, h=120); W.paste(s, (x+20, yy+10), s); x += s.width+40; s = fit(whole, h=60); W.paste(s, (x+20, yy+40), s)
    s = Image.new("RGB", (1280, 800), NIGHT); p = Image.open("game/assets/art/splash.png"); s.paste(p, ((1280-p.width)//2, (800-p.height)//2), p); W.paste(s.resize((576, 360), Image.LANCZOS), (36, 1170)); s = Image.new("RGB", (1920, 1080), NIGHT); s.paste(p, ((1920-p.width)//2, (1080-p.height)//2), p); W.paste(s.resize((600, 338), Image.LANCZOS), (640, 1170)); os.makedirs("out", exist_ok=True); W.save("out/library.png")

if __name__ == "__main__":
    os.makedirs(D, exist_ok=True); the_words("logo" in sys.argv)
    capsule().save(D+"capsule.png", optimize=True); header().save(D+"header.png", optimize=True); hero().save(D+"hero.png", optimize=True); roomy(logo()).save(D+"logo.png", optimize=True); splash().save("game/assets/art/splash.png", optimize=True)
    i = icon(256); i.save(D+"icon.png", optimize=True); i.save("game/icon.png", optimize=True); sizes = [16, 20, 24, 32, 40, 48, 64, 128, 256]; all_ = [icon(n) for n in sizes]; all_[-1].save("game/icon.ico", sizes=[(n, n) for n in sizes], append_images=all_[:-1]); library()
