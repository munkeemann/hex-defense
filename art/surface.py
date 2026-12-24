"""python art/surface.py   -> game/assets/water/surface.png : the one hand-made sheet behind water and land. It tiles.
R soft patches | G brush strokes, all leaning one way (0.5 = nothing) | B round lobes (foam scallops) | A distance to a net of curved lines (sunlight on the river bed)"""
import numpy as np, os
from PIL import Image
N = 1024; R = np.random.default_rng(7); Y, X = np.mgrid[0:N, 0:N]/N; H = os.path.dirname(os.path.abspath(__file__))
def norm(a, lo=.5, hi=99.5): p, q = np.percentile(a, (lo, hi)); return np.clip((a-p)/(q-p), 0, 1)
def blobs(size, seed, stretch=1.0, lean=0.0):
    """round soft noise that tiles; size = how many patches across"""
    f = np.fft.fftfreq(N, 1/N); fx, fy = np.meshgrid(f, f); a = fx*np.cos(lean)+fy*np.sin(lean); b = (-fx*np.sin(lean)+fy*np.cos(lean))/stretch
    g = np.fft.fft2(np.random.default_rng(seed).standard_normal((N, N))); r = np.hypot(a, b); return norm(np.real(np.fft.ifft2(g*np.exp(-((r-size)/(size*.45))**2))), .2, 99.8)
def points(n, jitter, seed):
    r = np.random.default_rng(seed); return [((i+.5+r.uniform(-jitter, jitter))/n, (j+.5+r.uniform(-jitter, jitter))/n) for j in range(n) for i in range(n)]
def nearest(pts, x, y):
    a = np.full((N, N), 9.); b = a.copy()
    for px, py in pts:
        dx = np.abs(x-px) % 1; dx = np.minimum(dx, 1-dx); dy = np.abs(y-py) % 1; dy = np.minimum(dy, 1-dy); d = np.hypot(dx, dy)
        b = np.where(d < a, a, np.minimum(b, d)); a = np.minimum(a, d)
    return a, b
soft = norm(blobs(4, 1)*.5+blobs(9, 2)*.32+blobs(20, 3)*.18)
# strokes: tapered, slightly bent dabs, a touch lighter or darker, in loose drifts so whole areas stay calm
g = np.full((N, N), .5); lean = np.radians(-62); drift = blobs(3.2, 11, 1.8, lean); made = 0
while made < 420:
    cx, cy = R.random(2)
    if drift[int(cy*N) % N, int(cx*N) % N] < .52+R.uniform(-.10, .10): continue
    made += 1; L = R.uniform(.022, .046); w = R.uniform(.0030, .0060); a = lean+R.normal(0, .17); bend = R.uniform(-.28, .28); v = R.choice([1, 1, -1])*R.uniform(.55, 1.0)
    s = int((L+.02)*N); u = (np.arange(-s, s+1))/N; dx, dy = np.meshgrid(u, u); t = dx*np.cos(a)+dy*np.sin(a); q = -dx*np.sin(a)+dy*np.cos(a)-bend*(t*t/L-L*.25)
    p = np.clip((t+L)/(2*L), 0, 1); wide = w*np.sin(np.pi*p**.7)**.8+1e-6; m = np.clip((wide-np.abs(q))/(1.6/N), 0, 1)*(np.abs(t) < L)*(.35+.65*p)
    ix = (int(cx*N)+np.arange(-s, s+1)) % N; iy = (int(cy*N)+np.arange(-s, s+1)) % N; sub = g[np.ix_(iy, ix)]; g[np.ix_(iy, ix)] = sub*(1-m)+(.5+.5*v)*m
f1, _ = nearest(points(15, .36, 5), X, Y); lobes = np.clip(1-f1*15/.80, 0, 1)
wx, wy = X+(blobs(5, 21)-.5)*.055+(blobs(13, 22)-.5)*.014, Y+(blobs(5, 23)-.5)*.055+(blobs(13, 24)-.5)*.014      # bent lines, no straight cell walls
a1, a2 = nearest(points(10, .36, 6), wx, wy); net = np.clip((a2-a1)*10/.75, 0, 1)
im = np.dstack([soft, g, lobes, net]); Image.fromarray((im*255+.5).astype(np.uint8), "RGBA").save(os.path.join(H, "..", "game", "assets", "water", "surface.png"))
os.makedirs(os.path.join(H, "shots"), exist_ok=True); Image.fromarray((np.vstack([np.hstack([soft, g]), np.hstack([lobes, net])])*255).astype(np.uint8)).resize((1200, 1200)).save(os.path.join(H, "shots", "surface.png")); print("OK surface.png")
# ---- second sheet: a closed bed of round river pebbles (RGB, as seen from above) and short painted grass (A, 0.5 = nothing). It covers 3.2 units.
N2 = 1024; U = 3.2; R = np.random.default_rng(12); Y, X = np.mgrid[0:N2, 0:N2]/N2
def rgb(h): return np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
KIN = [[rgb(c) for c in k] for k in (("b2614a", "9a5440", "c48657", "8f5f55"), ("5d7188", "7a8898", "8f9aa4", "4f6177"), ("e6d3ab", "cfb78d", "f0e6cc", "b89a72"), ("a59c8d", "8d867b", "b7a68c", "77716c"))]
kin = [blobs(2.4, 60+k) for k in range(4)]; bed = np.ones((N2, N2, 3))*rgb("5b4d3e")*(.86+.28*soft[..., None]); put_ = []
def near_free(x, y, r): return all(min(abs(x-a), 1-abs(x-a))**2+min(abs(y-b), 1-abs(y-b))**2 > ((r+c)*.90)**2 for a, b, c in put_)
for n, r0, r1 in ((60, .088, .118), (330, .058, .082), (620, .036, .054), (900, .020, .032)):
    for _ in range(n):
        for _ in range(12):
            r = R.uniform(r0, r1)/U; x, y = R.random(2)
            if near_free(x, y, r): put_.append((x, y, r)); break
for x, y, r in put_:
    s = int(r*1.3*N2)+3; u = np.arange(-s, s+1)/N2; ix = (int(x*N2)+np.arange(-s, s+1)) % N2; iy = (int(y*N2)+np.arange(-s, s+1)) % N2; dx, dy = np.meshgrid(u, u); a = R.uniform(0, 3.14); q = R.uniform(.74, .98); e, f = (dx*np.cos(a)+dy*np.sin(a))/r, (-dx*np.sin(a)+dy*np.cos(a))/(r*q)
    th = np.arctan2(f, e); rho = np.hypot(e, f)*(1+.05*np.sin(2*th+R.uniform(0, 6))+.035*np.sin(3*th+R.uniform(0, 6))); aa = 1.2/(r*N2); m = np.clip((1-rho)/aa+.5, 0, 1); shade = np.clip((1.30-rho)/.30, 0, 1)
    w = np.array([k[iy[s], ix[s]] for k in kin])**6*np.array([.55, 1, .9, 1.1]); w = w/w.sum()*.88+.03; c = KIN[R.choice(4, p=w/w.sum())][R.integers(4)]*R.uniform(.90, 1.10)
    dome = .66+.40*np.sqrt(np.clip(1-rho**2, 0, 1)); lx, ly = dx/r+.30, dy/r-.10; dab = np.clip(1-np.hypot(lx*1.1, ly*1.6)/.46, 0, 1)**.7*.20; low = np.clip((dx/r-dy/r*.4)*.9, 0, 1)*.20*np.clip(rho, 0, 1)
    sub = bed[np.ix_(iy, ix)]; sub = sub*(1-.45*(shade*(1-m))[..., None]); bed[np.ix_(iy, ix)] = sub*(1-m[..., None])+np.clip(c[None, None]*(dome-low)[..., None]+dab[..., None], 0, 1)*m[..., None]
g2 = np.full((N2, N2), .5)          # tufts of short blades standing up in the picture (toward -z, away from the player): dark foot, pale tip
def blade(x, y, L, w, lean, v0, v1):
    s = int((L+.01)*N2); u = np.arange(-s, s+1)/N2; dx, dy = np.meshgrid(u, u); t = np.clip(-dy/L, 0, 1); q = dx-lean*L*t**1.6; wide = w*np.clip(1.05-t, 0, 1)**.6*(.55+.9*np.minimum(t, .4)); m = np.clip((wide-np.abs(q))/(1.1/N2)+.5, 0, 1)*(dy <= 0)*(-dy < L); ix = (int(x*N2)+np.arange(-s, s+1)) % N2; iy = (int(y*N2)+np.arange(-s, s+1)) % N2
    sub = g2[np.ix_(iy, ix)]; g2[np.ix_(iy, ix)] = sub*(1-m)+(v0+(v1-v0)*t**.9)*m
thick = blobs(5, 71); tufts = sorted([(R.random(), R.random()) for _ in range(680)], key=lambda p: p[1])
for x, y in tufts:
    if thick[int(y*N2), int(x*N2)] < R.uniform(.25, .60): continue
    k = R.integers(3, 8); big = R.uniform(.7, 1.25); tone = R.uniform(-.10, .12)
    for j in range(k): t = (j-(k-1)/2)/max(1, k-1); blade(x+t*.014*big+R.normal(0, .002), y+R.normal(0, .002), (.036-.016*abs(t)*2)*big*R.uniform(.8, 1.15), .0034*big*R.uniform(.8, 1.2), t*1.1+.18+R.normal(0, .12), .16+tone*.5, .84+tone)
im = np.dstack([np.clip(bed, 0, 1), np.clip(g2, 0, 1)]); Image.fromarray((im*255+.5).astype(np.uint8), "RGBA").save(os.path.join(H, "..", "game", "assets", "water", "gravel.png")); Image.fromarray(np.hstack([(im[..., :3]*255).astype(np.uint8), np.repeat((g2[..., None]*255).astype(np.uint8), 3, 2)])).save(os.path.join(H, "shots", "gravel.png")); print("OK gravel.png", len(put_), "pebbles")
