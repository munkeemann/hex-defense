"""python art/stone.py [sandstone] [granite] [snow] [cliff]   -> game/assets/water/sandstone.png, granite.png, snow.png, cliff.png : painted sheets that the ground shaders lay over high land by its place in the world, never by hexagon. All tile.
They hold no colour of their own: the ground's plain colour is multiplied with RGB * 2 (snow: * 1.25), and on the average nothing changes, so land far away keeps its tone. Light falls from the upper left, as in the game.
sandstone 20 units wide, layers along x | granite 20 | snow 32, with the tracks of animals | cliff 12, up is up. A: sandstone, granite = where moss begins to grow, snow = where the stone below shows first, cliff = runs of water"""
import numpy as np, os, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "..", "game", "assets", "water"); os.makedirs(os.path.join(H, "shots"), exist_ok=True)
N = 2048; U = 20.0; Y, X = np.mgrid[0:N, 0:N]/N; ALL = [a for a in sys.argv[1:] if not a.startswith("-")] or ["sandstone", "granite", "snow", "cliff"]
def norm(a, lo=.5, hi=99.5): p, q = np.percentile(a, (lo, hi)); return np.clip((a-p)/(q-p), 0, 1)
def blobs(size, seed, stretch=1.0):
    """soft noise that tiles, size patches across; stretch > 1: longer along x"""
    f = np.fft.fftfreq(N, 1/N); fx, fy = np.meshgrid(f, f); r = np.hypot(fx*stretch, fy); g = np.fft.fft2(np.random.default_rng(seed).standard_normal((N, N)))
    return norm(np.real(np.fft.ifft2(g*np.exp(-((r-size)/(size*.45))**2))))
def cells(nx, ny, jitter, seed, x, y, sx=1.0, sy=1.0):
    """way to the border between the two nearest points, in units, and which point is nearest"""
    r = np.random.default_rng(seed); P = [((i+.5*(j % 2)+.5+r.uniform(-jitter, jitter))/nx, (j+.5+r.uniform(-jitter, jitter))/ny) for j in range(ny) for i in range(nx)]
    a = np.full((N, N), 9.); b = a.copy(); ax = np.zeros((N, N)); ay = ax.copy(); bx = ax.copy(); by = ax.copy(); w = np.zeros((N, N), int)
    for k, (px, py) in enumerate(P):
        dx = (x-px+.5) % 1-.5; dy = (y-py+.5) % 1-.5; d = np.hypot(dx*sx, dy*sy); m = d < a; n = ~m & (d < b)
        b = np.where(m, a, np.where(n, d, b)); bx = np.where(m, ax, np.where(n, dx, bx)); by = np.where(m, ay, np.where(n, dy, by)); a = np.where(m, d, a); ax = np.where(m, dx, ax); ay = np.where(m, dy, ay); w = np.where(m, k, w)
    gap = np.hypot((ax-bx)*sx, (ay-by)*sy)+1e-6; return (b*b-a*a)/(2*gap)*U, w
def way(line, thin):
    """units to the nearest drawn line (at most 0.4), all round the sheet; thin (0 to 1) lets a line taper off"""
    k = 44; g = np.where(line, 0.0, 99.0); g = np.min([np.roll(g, o, 0)+abs(o) for o in range(-k, k+1)], axis=0)**2; d = np.sqrt(np.min([np.roll(g, o, 1)+o*o for o in range(-k, k+1)], axis=0))*U/N
    f = np.fft.fftfreq(N); thin = np.real(np.fft.ifft2(np.fft.fft2(thin)*np.exp(-2*(np.pi*8)**2*(f[:, None]**2+f[None]**2)))); return np.minimum(d+thin*.030, .4)
def soft(a, px): f = np.fft.fftfreq(N); return np.real(np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*(np.pi*px)**2*(f[:, None]**2+f[None]**2))))
def ramp(a, lo, hi): t = np.clip((a-lo)/(hi-lo), 0, 1); return t*t*(3-2*t)
def slope(h): return (np.roll(h, -1, 1)-np.roll(h, 1, 1))*N/U/2, (np.roll(h, -1, 0)-np.roll(h, 1, 0))*N/U/2
def rgb(*c): return np.array(c, float)
def tint(im, m, c): im *= 1+(rgb(*c)-1)*m[..., None]
def shift(a, x, y): return np.roll(a, (int(round(y*N/U)), int(round(x*N/U))), (0, 1))
def spot(x, y, r):
    """the part of the sheet round a place: its rows and columns, and how far each dot lies from there, in units"""
    s = int(r*N/U)+2; ix, iy = int(x*N/U), int(y*N/U); u = np.arange(-s, s+1); dx, dy = np.meshgrid((ix+u)*U/N-x, (iy+u)*U/N-y); return np.ix_((iy+u) % N, (ix+u) % N), dx, dy
def dabs(n, seed, lean, L, W, where=None):
    """brush strokes, light and dark, -1 to 1; lean(x, y) says which way they go"""
    R = np.random.default_rng(seed); s = np.zeros((N, N))
    for _ in range(n):
        x, y = R.uniform(0, U, 2)
        if where is not None and where[int(y*N/U) % N, int(x*N/U) % N] < R.random(): continue
        l, w = R.uniform(*L), R.uniform(*W); a = lean(x, y)+R.normal(0, .13); i, dx, dy = spot(x, y, l); p, q = dx*np.cos(a)+dy*np.sin(a), -dx*np.sin(a)+dy*np.cos(a); q = q-R.uniform(-.25, .25)*(p*p/l-l*.25); t = np.clip((p+l)/(2*l), 0, 1)
        m = np.clip((w*np.sin(np.pi*t**.7)**.7-np.abs(q))/(.010+.25*w)+.3, 0, 1)*(np.abs(p) < l)*(.4+.6*t); s[i] = s[i]*(1-m)+R.choice([-1, 1])*R.uniform(.45, 1)*m
    return s
def lines(paths):
    """cracks along paths [(points, width)]: 0 to 1, thin at both ends"""
    k = np.zeros((N, N))
    for P, w in paths:
        n = len(P)-1
        for j in range(n):
            (x0, y0), (x1, y1) = P[j], P[j+1]; e = np.hypot(x1-x0, y1-y0); i, dx, dy = spot((x0+x1)/2, (y0+y1)/2, e/2+.09); ux, uy = (x1-x0)/e, (y1-y0)/e; p, q = dx*ux+dy*uy, -dx*uy+dy*ux; t = np.clip((p+e/2)/e, 0, 1); d = np.hypot(p-np.clip(p, -e/2, e/2), q); f = (j+t)/n; ww = w*(.25+.75*np.sin(np.pi*np.clip(f, .02, .98))**.7); k[i] = np.maximum(k[i], np.clip((ww-d)/.012+.5, 0, 1))
    return k
def walk(R, x, y, a, l, wild=.45, step=.11):
    P = [(x, y)]; b = a
    for _ in range(max(2, int(l/step))): b = a+(b-a)*.6+R.normal(0, wild); s = step*R.uniform(.6, 1.4); P.append((P[-1][0]+np.cos(b)*s, P[-1][1]+np.sin(b)*s))
    return P
def stones(im, spots, seed, tones, lx=-.58, ly=-.81, flat=.75):
    """pebbles and rubble that lie on the ground: a shadow on the side away from the light, a round light back, a corner or two knocked off"""
    R = np.random.default_rng(seed)
    for x, y, r in spots:
        i, dx, dy = spot(x, y, r*2.1); a = R.uniform(0, 3.14); e, f = dx*np.cos(a)+dy*np.sin(a), (-dx*np.sin(a)+dy*np.cos(a))/R.uniform(.62, .95); th = np.arctan2(f, e); ph = R.uniform(0, 6.28, 2); shape = lambda ex, ey: np.hypot(ex, ey)/r*(1+.09*np.cos(3*th+ph[0])+.05*np.cos(5*th+ph[1])); rho = shape(e, f)
        sx, sy = dx+lx*r*.55, dy+ly*r*.55; sh = np.clip((1.10-np.hypot(sx, sy)/r)/.35, 0, 1)*.55; m = np.clip((1-rho)*r/.012+.5, 0, 1); lit = np.clip((dx*lx+dy*ly)/r, -1, 1); c = rgb(*tones[R.integers(len(tones))])*R.uniform(.92, 1.08); body = c*(1.0+.26*np.round(lit*2.2)/2.2*flat)[..., None]
        s = im[i]; s = s*(1-sh[..., None]*(1-m[..., None])*rgb(.62, .58, .48)); im[i] = s*(1-m[..., None])+body*m[..., None]
def pits(im, spots, seed, deep=.45, lx=-.58, ly=-.81):
    """small chips knocked out of the surface: dark under the edge toward the light, a light lower lip"""
    R = np.random.default_rng(seed)
    for x, y, r in spots:
        i, dx, dy = spot(x, y, r*1.6); a = R.uniform(0, 3.14); q = R.uniform(.45, .85); e, f = dx*np.cos(a)+dy*np.sin(a), (-dx*np.sin(a)+dy*np.cos(a))/q; th = np.arctan2(f, e); n = R.integers(3, 6); o = R.uniform(0, 6.28); rho = np.hypot(e, f)/r*(.80+.24*np.abs(np.cos((th+o)*n/2)))
        lit = (dx*lx+dy*ly)/r; m = np.clip((1-rho)*r/.016+.5, 0, 1); lip = np.clip(1-np.abs(rho-1.10)/.20, 0, 1)*np.clip(-lit*1.6, 0, 1); im[i] *= (1-m*deep*np.clip(.35+lit*.9, .12, 1)+lip*.20)[..., None]
def scatter(n, seed, r0, r1, where=None, power=2.0):
    R = np.random.default_rng(seed); o = []
    for _ in range(n*12):
        x, y = R.uniform(0, U, 2)
        if len(o) < n and (where is None or where[int(y*N/U) % N, int(x*N/U) % N] > R.random()): o.append((x, y, r0+(r1-r0)*R.random()**power))
    return o
def cut(im, k, dark, lip, lx=.026, ly=.036):
    """cracks go in dark, and the edge that looks at the light shines"""
    im *= (1+np.clip(shift(k, lx, ly)-k, 0, 1)*lip)[..., None]; im *= 1-k[..., None]*(1-rgb(*dark))
def keep(name, im, a, top=2.0, mean=1.0):
    if mean: im = im/im.mean((0, 1))*mean
    o = np.dstack([im/top, a]); Image.fromarray((np.clip(o, 0, 1)*255+.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, name+".png"))
    plain = {"sandstone": (.376, .223, .069), "granite": (.274, .242, .270), "snow": (.92, .93, .95), "cliff": (.29, .26, .28)}[name]; v = np.clip(im*rgb(*plain)*(1.45 if name != "snow" else 1), 0, 1)**(1/2.2)          # as it looks on its ground, twice in each direction and small, and one part as large as it is close by
    s = Image.fromarray((v*255).astype(np.uint8)); q = s.resize((700, 700), Image.BOX); b = Image.new("RGB", (2100, 1400)); [b.paste(q, (x*700, y*700)) for x in (0, 1) for y in (0, 1)]; b.paste(s.crop((0, 0, 700, 1400)), (1400, 0)); b.save(os.path.join(H, "shots", name+".png")); print("OK", name, flush=True)

# ------------------------------------------------------------------ sandstone: long winding layers, each worn in its own way and ending in a small step
if "sandstone" in ALL:
    U = 20.0; bend = (blobs(2, 41, 1.6)-.5)*.21+(blobs(5, 42, 2.0)-.5)*.045+(blobs(16, 43, 2.0)-.5)*.012+(blobs(50, 48)-.5)*.0016; t = (Y+bend) % 1; bx, by = slope(bend); lean = lambda x, y: np.arctan2(-bx[int(y*N/U) % N, int(x*N/U) % N]*U, 1+by[int(y*N/U) % N, int(x*N/U) % N]*U)
    steep = np.clip(np.hypot(bx*U, 1+by*U), .5, 3); edges = np.array([0, .055, .12, .24, .30, .39, .50, .555, .65, .735, .80, .91]); L = np.searchsorted(edges, t, side="right")-1; into = (t-edges[L])*U/steep; left = (np.append(edges, 1.0)[L+1]-t)*U/steep
    hue = np.array([(1.10, 1.08, 1.02), (.88, .84, .78), (1.02, 1.0, .98), (1.18, 1.18, 1.14), (.92, .90, .88), (1.06, 1.02, .94), (.84, .80, .76), (1.12, 1.12, 1.12), (.95, .92, .86), (1.08, 1.05, 1.0), (.90, .85, .78), (1.01, 1.0, .97)]); im = hue[L]*np.ones((N, N, 1)); im = np.dstack([soft(im[..., k], 3) for k in range(3)])
    fade = .35+.65*ramp(blobs(6, 46), .25, .65); im *= (1+.16*np.exp(-(left/.07)**2)*fade-.34*np.exp(-(into/.045)**2)*fade-.13*np.exp(-into/.28)*fade+.05*np.exp(-left/.35))[..., None]          # a light lip, the shadow under it, and then the layer grows lighter again
    fine = np.sin(t*2*np.pi*64+blobs(7, 44, 2)*7)+.6*np.sin(t*2*np.pi*151+blobs(9, 49, 2)*9); im *= (1-.085*ramp(fine, .5, 1.3)*ramp(blobs(7, 45, 3), .35, .6)+.05*ramp(-fine, .6, 1.3)*ramp(blobs(6, 58, 3), .4, .65))[..., None]          # thin lines of the bedding, drawn here and there
    worn = ramp(blobs(8, 61, 2)+.22*(blobs(34, 62, 2)-.5), .60, .68); tint(im, worn, (1.13, 1.12, 1.10)); tint(im, np.clip(shift(worn, 0, .05)-worn, 0, 1), (.86, .84, .82)); damp = ramp(blobs(7, 63, 1.5)+.2*(blobs(30, 64, 2)-.5), .66, .76); tint(im, damp, (.90, .86, .84))
    im *= (1+.085*dabs(3000, 65, lean, (.10, .42), (.016, .050)))[..., None]; im *= (1+.07*dabs(700, 66, lean, (.4, 1.0), (.05, .11)))[..., None]
    pits(im, scatter(420, 67, .025, .085, ramp(blobs(6, 68), .35, .7))+scatter(70, 69, .09, .17), 70, .42, -.15, -.98); nest = ramp(blobs(8, 71), .55, .8)
    cx = X+(blobs(3, 51)-.5)*.10+(blobs(11, 52)-.5)*.022+(blobs(36, 55)-.5)*.004; cy = Y+(blobs(3, 53)-.5)*.10+(blobs(11, 54)-.5)*.022+(blobs(36, 56)-.5)*.004; d2, _ = cells(3, 4, .30, 9, cx, cy, .8, 1.0); shut2 = ramp(blobs(5, 57), .20, .34); line = (d2 < .012) & (shut2 < .98); line &= soft(line*1.0, 9) < .24; d2 = way(line, shut2); R = np.random.default_rng(72); at = np.argwhere(line & (shut2 < .5)); side = []
    for _ in range(6): y, x = at[R.integers(len(at))]*U/N; a = lean(x, y)+R.choice([0, 3.14])+R.normal(0, .45); side.append((walk(R, x, y, a, R.uniform(.5, 1.7)), R.uniform(.009, .017)))
    for _ in range(3): x, y = R.uniform(0, U, 2); side.append((walk(R, x, y, lean(x, y)+R.normal(1.2, .5), R.uniform(.35, 1.0)), R.uniform(.007, .013)))
    im *= (1-.16*np.exp(-d2/.07))[..., None]; k = np.maximum(np.clip((.034+.018*(blobs(40, 73)-.5)-d2)/.014+.5, 0, 1), lines(side)*.8); cut(im, k, (.30, .25, .23), .34, .006, .044)
    stones(im, scatter(620, 74, .022, .075, nest)+scatter(110, 75, .03, .08, np.exp(-d2/.10)), 76, ((1.25, 1.2, 1.12), (.92, .88, .84), (1.08, 1.06, 1.1), (.80, .72, .66)), -.15, -.98)
    broad = blobs(5, 79, 1.4); tint(im, ramp(broad+.12*(blobs(22, 80, 2)-.5), .56, .64), (1.13, 1.09, 1.0)); tint(im, 1-ramp(broad+.12*(blobs(22, 81, 2)-.5), .30, .38), (.86, .82, .84))          # broad patches, laid on with a wide brush
    keep("sandstone", im, np.clip(blobs(26, 77)*.65+blobs(90, 78)*.35, 0, 1))
# ------------------------------------------------------------------ granite: slabs two to four units wide with chipped edges, rubble in the joints, lichen
if "granite" in ALL:
    U = 20.0; wx = X+(blobs(4, 31)-.5)*.040+(blobs(14, 32)-.5)*.010+(blobs(40, 38)-.5)*.0030; wy = Y+(blobs(4, 33)-.5)*.040+(blobs(14, 34)-.5)*.010+(blobs(40, 39)-.5)*.0030; d, w = cells(4, 6, .36, 5, wx, wy); shut = ramp(blobs(6, 35), .30, .44); line = (d < .012) & (shut < .98); g = way(line, shut)
    R = np.random.default_rng(6); tone = R.permutation(np.linspace(-1, 1, 24)); im = (1+tone*.09)[w][..., None]*(1+R.uniform(-.018, .018, (24, 3))*rgb(1, .4, 1))[w]; im = np.dstack([soft(im[..., k], 14) for k in range(3)])
    face, _ = cells(13, 17, .42, 8, wx, wy); gx, gy = slope(soft(np.minimum(d, .34), 5)); im *= (1-.17*(gx*-.58+gy*-.81)*ramp(d, .40, .10))[..., None]          # each slab is a little round: light toward the light, dark on the other side
    im *= (1-.05*np.exp(-face/.03)*ramp(blobs(9, 90), .45, .6))[..., None]; big = blobs(6, 37); im *= (1+.13*(big-.5)+.12*(blobs(17, 91)-.5))[..., None]; worn = ramp(blobs(9, 92)+.25*(blobs(40, 93)-.5), .62, .70); tint(im, worn, (1.10, 1.10, 1.09)); tint(im, np.clip(shift(worn, .03, .045)-worn, 0, 1), (.86, .86, .89))
    way_ = R.uniform(0, 3.14, 24); im *= (1+.08*dabs(2800, 94, lambda x, y: way_[w[int(y*N/U) % N, int(x*N/U) % N]], (.08, .34), (.016, .050)))[..., None]
    grain = blobs(170, 36); im *= (1-.17*ramp(grain, .80, .92)*ramp(blobs(5, 40), .3, .6)+.15*ramp(grain, .20, .09)*ramp(blobs(6, 41), .3, .6))[..., None]
    pits(im, scatter(200, 95, .025, .08)+scatter(60, 96, .08, .15), 97, .38)
    chip = ramp(blobs(34, 98), .60, .74)*ramp(blobs(11, 99), .3, .5); notch = np.clip((.030+.125*chip-g)/.02, 0, 1); tint(im, notch, (.70, .68, .74)); im *= (1+.40*np.clip(shift(notch, .030, .042)-notch, 0, 1))[..., None]; im *= (1-.14*np.exp(-g/.08))[..., None]
    at = np.argwhere(line & (shut < .5)); side = []
    for _ in range(6): y, x = at[R.integers(len(at))]*U/N; side.append((walk(R, x, y, R.uniform(0, 6.28), R.uniform(.4, 1.5), .4), R.uniform(.008, .015)))
    cut(im, np.maximum(np.clip((.030-g)/.014+.5, 0, 1), lines(side)*.75), (.33, .31, .36), .36); stones(im, scatter(520, 100, .024, .085, np.exp(-(g/.09)**2)*ramp(blobs(8, 101), .3, .6))+scatter(190, 102, .018, .055), 103, ((1.22, 1.2, 1.2), (.90, .90, .95), (1.06, 1.02, 1.0), (.76, .75, .82)))
    warm = ((1.07, 1.10, .84), (1.24, 1.25, 1.16), (.88, .97, .78))          # lichen: families of small rounds that grow into one another
    for x, y, _ in scatter(150, 104, .1, .2, ramp(blobs(7, 105), .50, .70)):
        i, dx, dy = spot(x, y, .30); far_ = R.uniform(.04, .11); m = np.zeros(dx.shape)
        for _ in range(R.integers(5, 16)): ox, oy = R.normal(0, far_, 2); q = R.uniform(.012, .055); d_ = np.hypot(dx-ox, dy-oy); m = np.maximum(m, np.clip((q-d_)/.014+.5, 0, 1)*(.55+.45*np.clip(d_/q, 0, 1)))
        im[i] *= 1+(rgb(*warm[R.choice(3, p=(.4, .35, .25))])-1)*m[..., None]
    broad = blobs(5, 107); tint(im, ramp(broad+.14*(blobs(20, 108)-.5), .56, .64), (1.14, 1.10, 1.02)); tint(im, 1-ramp(broad+.14*(blobs(20, 109)-.5), .30, .38), (.84, .85, .92))
    keep("granite", im, np.clip(blobs(26, 106)*.65+blobs(90, 107)*.35, 0, 1))
# ------------------------------------------------------------------ snow: drifts, ripples and crusts as the wind left them, all light and blue shade; tracks, twigs, tips of stone
if "snow" in ALL:
    U = 32.0; h = np.full((N, N), .5); R = np.random.default_rng(3)
    def dent(x, y, a, lx, ly, deep=1.0, toes=0):
        """one paw or hoof: x, y in units, looking along a, half length lx, half width ly"""
        r = max(lx, ly)*2.2; s = int(r*N/U)+2; ix, iy = int(x/U*N), int(y/U*N); u = np.arange(-s, s+1); dx, dy = np.meshgrid((ix+u)/N*U-x, (iy+u)/N*U-y); p, q = dx*np.cos(a)+dy*np.sin(a), -dx*np.sin(a)+dy*np.cos(a)
        f = np.hypot(p/lx, q/ly)
        if toes == 2: f = np.hypot((p-.1*lx)/lx, (np.abs(q)-.52*ly)/(ly*.44))          # a cloven hoof
        if toes == 4: f = np.hypot((p+.35*lx)/(lx*.62), q/(ly*.80)); f = np.minimum(f, np.min([np.hypot((p-a_*lx)/(lx*.30), (q-b_*ly)/(ly*.30)) for a_, b_ in ((.42, .72), (.80, .26), (.80, -.26), (.42, -.72))], axis=0))
        i = np.ix_((iy+u) % N, (ix+u) % N); inn = np.clip((1.12-f)/.30, 0, 1)*deep; out = np.exp(-((f-1.35)/.22)**2)*.55*deep*(f > 1.05); g = h[i]; h[i] = np.where(g < .5, g, np.maximum(g, .5+.5*out))*(1-inn)+(.5-.5*deep)*inn
    def track(kind, x0, y0, mx, my, seed):
        """from (x0, y0) to the same place mx, my sheets further, winding"""
        r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 4); am = r.uniform(.5, 1.0, 4)*np.array([2.6, 1.3, .5, .25]); t = np.linspace(0, 1, 6000); s = sum(a*np.sin(2*np.pi*(k+1)*t*(1 if k < 2 else 2)+p) for k, (a, p) in enumerate(zip(am, ph))); n = np.array([-my, mx])/np.hypot(mx, my)
        px, py = x0+mx*U*t+n[0]*s, y0+my*U*t+n[1]*s; way = np.concatenate([[0], np.cumsum(np.hypot(np.diff(px), np.diff(py)))]); step = {"fox": .30, "deer": .46, "hare": 1.05, "bird": .26}[kind]; k = int(way[-1]/step)
        for i in range(k):
            q = i*way[-1]/k; x, y = np.interp(q, way, px), np.interp(q, way, py); x2, y2 = np.interp(q+.05, way, px), np.interp(q+.05, way, py); a = np.arctan2(y2-y, x2-x) if q+.05 < way[-1] else a; c, e = np.cos(a), np.sin(a); side = 1 if i % 2 else -1
            def at(f, l): return x+c*f-e*l, y+e*f+c*l
            if kind == "fox": dent(*at(R.normal(0, .015), .045*side), a+R.normal(0, .08), .092, .070, .85, 4)
            if kind == "deer": dent(*at(R.normal(0, .02), .085*side), a+.10*side, .105, .078, 1.0, 2)
            if kind == "bird": [dent(*at(.05*np.cos(b), .05*np.sin(b)+.045*side), a+b, .060, .013, .75) for b in (-.5, 0, .5, 3.14)]
            if kind == "hare":
                for f, l, lx, ly in ((.20, .10, .115, .050), (.17, -.10, .115, .050), (-.12, .025, .058, .042), (-.30, -.02, .058, .042)): dent(*at(f+R.normal(0, .01), l), a, lx, ly, .9)
    track("deer", 3, 6, 1, 1, 1); track("fox", 2, 23, 1, 0, 2); track("hare", 25, 1, 0, 1, 5); track("bird", 9, 12, 0, 1, 11)
    warp = (blobs(3, 110)-.5)*.16+(blobs(9, 111)-.5)*.030+(blobs(26, 112)-.5)*.006; saw = lambda n, s: (lambda q: np.where(q < .72, q/.72, (1-q)/.28))((Y*n+X*s+warp*n) % 1)          # a long back to the wind, a short steep lee side
    drift = saw(9, 3); field = ramp(blobs(5, 113), .36, .58); ripple = saw(58, 19); ripple = soft(ripple, 1.6); top = soft(drift, 5)*.30*(.45+.55*blobs(4, 114))+ripple*.052*field+blobs(4, 115)*.55+blobs(12, 116)*.10
    crust = np.zeros((N, N))
    for s, c in ((117, .60), (118, .66)): q = blobs(6, s, 1.8)+.09*(blobs(26, s+10)-.5)+.018*(blobs(70, s+20)-.5); crust += soft((q > c)*1.0, 1.1)*.050
    gx, gy = slope(top+crust); lit = -(gx*-.50+gy*-.86); shade = np.clip(-lit*1.9, 0, 1)**.85; edge = np.clip(lit*1.2, 0, 1)
    im = np.full((N, N, 3), .945); im *= (1+.045*dabs(2200, 119, lambda x, y: .32, (.2, .8), (.03, .09)))[..., None]; hollow = ramp(blobs(6, 120)+.15*(blobs(20, 121)-.5), .55, .85); tint(im, hollow, (.80, .87, .985)); tint(im, shade, (.52, .65, .93)); im += (edge*.09)[..., None]
    dent_ = np.clip(1-2*h, 0, 1); rim = np.clip(2*h-1, 0, 1); tint(im, dent_, (.42, .54, .84)); im *= (1-.45*np.clip(shift(h, .035, .05)-h, 0, .5)*2*(dent_ > .05))[..., None]; im += (rim*.10)[..., None]
    twigs = [(walk(R, *R.uniform(0, U, 2), R.uniform(0, 6.28), R.uniform(.35, 1.0), .35, .08), R.uniform(.014, .026)) for _ in range(44)]; twigs += [(walk(R, *P[len(P)//2], R.uniform(0, 6.28), .2, .3, .07), .009) for P, _ in twigs[:22]]; k = lines(twigs); tint(im, np.clip(shift(k, .035, .05)-k, 0, 1), (.55, .66, .92)); tint(im, k, (.30, .23, .21))
    stones(im, scatter(70, 122, .04, .16), 123, ((.46, .43, .47), (.56, .52, .55), (.40, .38, .44))); spark = scatter(420, 124, .012, .022)
    for x, y, r in spark: i, dx, dy = spot(x, y, .07); m = np.clip(1-np.minimum(np.abs(dx)*5+np.abs(dy), np.abs(dy)*5+np.abs(dx))/(r*3), 0, 1); im[i] += m[..., None]*.35
    keep("snow", im, np.clip(blobs(20, 125)*.55+blobs(80, 126)*.45, 0, 1), 1.25, 0)
# ------------------------------------------------------------------ cliffs: strata, hewn facets, chips and thin cracks, seen from the front
if "cliff" in ALL:
    U = 12.0; bend = (blobs(2, 130, 1.5)-.5)*.05+(blobs(7, 131, 2)-.5)*.018+(blobs(26, 132, 2)-.5)*.005; t = (Y+bend) % 1; edges = np.array([0, .05, .13, .17, .28, .34, .43, .47, .57, .66, .70, .81, .90, .95]); L = np.searchsorted(edges, t, side="right")-1; into = (t-edges[L])*U; left = (np.append(edges, 1.0)[L+1]-t)*U; R = np.random.default_rng(133)
    im = (1+R.permutation(np.linspace(-.10, .10, 14))[L])[..., None]*np.ones(3); im = np.dstack([soft(im[..., k], 3) for k in range(3)]); fade = ramp(blobs(6, 134, 2), .28, .62); im *= (1-.24*np.exp(-(into/.026)**2)*fade-.08*np.exp(-into/.14)*fade+.15*np.exp(-(left/.034)**2)*fade)[..., None]
    wx, wy = X+(blobs(9, 135)-.5)*.05+(blobs(36, 136)-.5)*.007, Y+(blobs(9, 137)-.5)*.04+(blobs(36, 138)-.5)*.007; d, w = cells(12, 20, .44, 12, wx, wy); im *= (1+R.uniform(-.085, .085, 240)[w])[..., None]; gx, gy = slope(soft(np.minimum(d, .10), 3)); im *= (1-.13*np.clip(gx*-.5+gy*-.86, -1, 1)*ramp(blobs(8, 139), .3, .55))[..., None]
    fine = np.sin(t*2*np.pi*47+blobs(8, 140, 2)*6); im *= (1-.075*ramp(fine, .55, .95)*ramp(blobs(7, 141, 2), .42, .62))[..., None]; im *= (1+.10*dabs(2600, 142, lambda x, y: .06, (.07, .34), (.012, .038)))[..., None]; im *= (1+.07*dabs(420, 143, lambda x, y: 1.57, (.2, .7), (.03, .08)))[..., None]
    grain = blobs(150, 144); im *= (1-.13*ramp(grain, .80, .92)+.11*ramp(grain, .20, .09))[..., None]; pits(im, scatter(330, 145, .02, .075)+scatter(70, 146, .07, .14), 147, .42, -.5, -.86)
    side = [(walk(R, *R.uniform(0, U, 2), R.choice([1.2, 1.9, 1.57, .5])+R.normal(0, .2), R.uniform(.35, 1.5), .5, .09), R.uniform(.007, .016)) for _ in range(64)]; cut(im, lines(side), (.42, .39, .42), .26, .018, .026)
    f = np.fft.fftfreq(N, 1/N); fx, fy = np.meshgrid(f, f); run = norm(np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(148).standard_normal((N, N)))*np.exp(-((np.abs(fx)-34)/18)**2-(fy/2.2)**2)))); keep("cliff", im, run)
