"""python art/boulders.py   -> game/assets/water/boulder.png, boulder_form.png : the rock of every wall in the land, one sheet of weathered boulders and thick slabs lying on each other, laid over the walls by their place in the world (game/shaders/boulder.gdshaderinc). It tiles.
20 units wide, 10 high, up is up. boulder: RGB * 2 is multiplied with the plain colour of the rock (it holds the dark gaps, the worn light edges, warm and cool stones), A = where moss grows first.
boulder_form: R, G = which way the surface looks (right, up), B = how far it stands out (1 = BOULDER_DEEP). The vertex shader reads B from a small mip level, so the net of a wall bulges with the very same stones."""
import numpy as np, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "..", "game", "assets", "water")
W, T, U, V = 2048, 1024, 20.0, 10.0; S = W/U; DEEP = 0.28; R = np.random.default_rng(41)
Y, X = np.mgrid[0:T, 0:W]; X = (X+.5)/S; Y = V-(Y+.5)/S          # units, y up
fx, fy = np.meshgrid(np.fft.fftfreq(W), np.fft.fftfreq(T)); fr = np.hypot(fx, fy)*S          # waves in a unit
def soft(a, r): return np.real(np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*(np.pi*r*fr)**2)))          # r in units
def norm(a, lo=.5, hi=99.5): p, q = np.percentile(a, (lo, hi)); return np.clip((a-p)/(q-p), 0, 1)
def noise(per, seed, sx=1.0, sy=1.0):
    """soft noise that tiles, 0 to 1, per = spots in a unit; sx, sy > 1: longer that way"""
    r = np.hypot(fx*sx, fy*sy)*S; return norm(np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).standard_normal((T, W)))*np.exp(-((r-per)/(per*.5))**2))))
def ramp(a, lo, hi): t = np.clip((a-lo)/(hi-lo), 0, 1); return t*t*(3-2*t)
def wrap(d, l): return (d+l/2) % l-l/2
def low(planes, k):
    """the lowest of many planes, their edges worn round over about k units"""
    m = np.min(planes, 0); return m-k*np.log(np.sum(np.exp(-(planes-m)/k), 0))
# ---------------------------------------------------------------- where they lie: the large ones first, then what fits between them
def scatter(kinds, tries, seed, near):
    r = np.random.default_rng(seed); L = []
    for n, (a0, a1), (b0, b1) in kinds:
        for _ in range(tries):
            if n <= 0: break
            x, y = r.uniform(0, U), r.uniform(0, V); a, b = r.uniform(a0, a1), r.uniform(b0, b1)
            if all((abs(wrap(x-q[0], U))/(a+q[2]))**2.4+(abs(wrap(y-q[1], V))/(b+q[3]))**2.4 > near for q in L): L.append((x, y, a, b)); n -= 1
    return L
def stone(x, y, a, b, r, top, warp):
    """one stone: a huge block of few broad planes: a shelf above, a face, a side turned away. Returns where it lies in the sheet and its height there"""
    u, v = a*1.45+b*.45+.15, b*1.45+a*.45+.15; i = np.arange(int((x-u)*S), int((x+u)*S)); j = np.arange(int((V-y-v)*S), int((V-y+v)*S)); at = np.ix_(j % T, i % W); dx, dy = np.meshgrid((i+.5)/S-x, V-(j+.5)/S-y)
    dx = dx+warp[0][at]; dy = dy+warp[1][at]; w = r.normal(0, .11); p, q = dx*np.cos(w)+dy*np.sin(w), -dx*np.sin(w)+dy*np.cos(w); P = []
    far = lambda t: (abs(a*np.cos(t))**2+abs(b*np.sin(t))**2)**.5
    def plane(t, d, g): P.append(top+g*(d-(p*np.cos(t)+q*np.sin(t))))          # level with the top at the way d from the middle, falling away toward t
    for t, l in [(1.5708, a), (3.1416, b), (-1.5708, a), (0, b)]: t += r.normal(0, .15); g = r.uniform(1.2, 2.3)*(.8 if t > 1 and t < 2 else 1); plane(t, far(t)*r.uniform(.88, 1.0)-top/g, g)          # above, left, below, right: it lies on a broad foot
    for t in [.7854, 2.3562, -.7854, -2.3562]:                                                                                               # some of its corners knocked off, those below less
        if r.random() < (.85 if t > 0 else .55): t = np.arctan2(np.sin(t)*a, np.cos(t)*b)+r.normal(0, .16); g = r.uniform(1.0, 2.1); plane(t, (a*abs(np.cos(t))+b*abs(np.sin(t)))*r.uniform(.70, .90)-top/g, g)
    plane(r.uniform(0, 6.28), 0, r.uniform(.05, .16))                                                                                        # the face
    s = r.choice([-1, 1]); t = 1.5708+s*r.uniform(1.15, 1.9); plane(t, far(t)*r.uniform(-.05, .35), r.uniform(.34, .70))                      # the side turned away
    t = 1.5708+r.normal(0, .38); plane(t, far(t)*r.uniform(.10, .50), r.uniform(.45, .90))                                                    # the shelf above
    if r.random() < .6: t = -1.5708+r.normal(0, .5); plane(t, far(t)*r.uniform(.25, .6), r.uniform(.25, .55))                                 # undercut below
    if r.random() < .5: t = r.uniform(0, 6.28); plane(t, far(t)*r.uniform(.45, .7), r.uniform(.5, .9))                                        # a corner gone
    return at, low(np.array(P), .019)
warp = [(noise(.55, 5)-.5)*.26+(noise(2.4, 6)-.5)*.050, (noise(.55, 7)-.5)*.26+(noise(2.4, 8)-.5)*.050]
back = scatter([(110, (1.2, 1.9), (1.0, 1.6))], 1500, 3, .075)
main = scatter([(14, (1.20, 1.60), (1.05, 1.40)), (22, (.74, 1.05), (1.35, 1.90)), (6, (1.45, 1.85), (.62, .80)), (40, (.84, 1.16), (.94, 1.30)), (5, (.46, .60), (.46, .62))], 2600, 11, .42)
high = np.full((T, W), 0.0); who = np.zeros((T, W), int); k = 0
for L, lo, hi, over in [(back, .04, .11, 0), (main, .15, .29, .010)]:
    for q, top in zip(L, np.sort(R.uniform(lo, hi, len(L)))):          # the later ones lie on the others and stay whole
        k += 1; at, h = stone(*q, R, top, warp); m = (h > high[at]-over) & (h > .03); high[at] = np.where(m, h, high[at]); who[at] = np.where(m, k, who[at])
high = np.clip(high, 0, None); high = np.where(high > .24, .24+.04*(1-np.exp(-(high-.24)/.04)), high); print(len(back), len(main), "stones, highest", round(high.max(), 3), "middle", round(high.mean(), 3))
# ---------------------------------------------------------------- the surface: hammered planes
rough = (noise(1.6, 21)-.5)*.022+(noise(4.0, 22)-.5)*.010+(noise(9, 23)-.5)*.0030; form = soft(high+rough*ramp(high, .02, .12), .013)
dx = (np.roll(form, -1, 1)-np.roll(form, 1, 1))*S/2; dy = (np.roll(form, 1, 0)-np.roll(form, -1, 0))*S/2
dx, dy = np.clip(dx, -2.0, 2.0), np.clip(dy, -2.0, 2.0); l = np.sqrt(1+dx*dx+dy*dy); nx, ny, nz = -dx/l, -dy/l, 1/l
# ---------------------------------------------------------------- paint
under = np.roll(soft(high, .09), int(.13*S), 0)          # what hangs over a place from above
gap = np.clip((soft(high, .042)-high)/.045, 0, 1); hole = np.clip((soft(high, .25)-high)/.13, 0, 1); lid = np.clip((under-high)/.13, 0, 1); deep = 1-ramp(high, .02, .11); edge = np.clip((form-soft(form, .030))/.013, 0, 1); ridge = np.clip((form-soft(form, .085))/.050, 0, 1)
r = np.random.default_rng(77); n = k+1; value, warm, lean = r.uniform(-1, 1, n)[who], r.uniform(-1, 1, n)[who], (r.random(n) < .5)[who]
def turned(per, seed, a): c, s = np.cos(a), np.sin(a); f = np.hypot((fx*c+fy*s)*2.4, -fx*s+fy*c)*S; return norm(np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).standard_normal((T, W)))*np.exp(-((f-per)/(per*.55))**2))))
stroke = np.where(lean, turned(3.0, 32, .5), turned(3.0, 33, -.9)); fine = np.where(lean, turned(8.0, 34, .5), turned(8.0, 35, -.9))          # brush strokes, each stone its own way
c = np.ones((T, W, 3)); c *= (1+.12*value)[..., None]; c *= 1+np.stack([.070*warm, .010*warm, -.095*warm], -1)          # no two stones alike
c *= (1+.15*(ramp(noise(.8, 31), .3, .7)-.5)+.13*(ramp(stroke, .36, .60)-.5)+.06*(ramp(fine, .40, .60)-.5))[..., None]
c *= (.46+.78*np.clip(.85*ny+.34*-nx+.44*nz, -.35, 1.2))[..., None]          # the open sky above: every face has its own light, in the shade too
worn = edge*ramp(noise(1.6, 36), .22, .60)*(.30+.70*ramp(ny, -.30, .35)); c = c*(1+(.50*worn+.22*ridge*ramp(ny, -.45, .30))[..., None]*np.array([1.0, 1.0, .94]))
lichen = ramp(noise(.9, 37)+.30*ny+.22*(noise(6, 38)-.5), .74, .94)*(1-gap); c = c*(1+lichen[..., None]*(np.array([1.18, 1.0, .62])-1)*.75)          # ochre where the weather sits
c *= (1-.66*gap**.8*(1-worn*.6))[..., None]; c *= (1-.52*hole)[..., None]; c *= (1-.45*lid)[..., None]; c *= 1-deep[..., None]*(1-np.array([.40, .43, .50]))
moss = np.clip(.62*ramp(gap+.9*hole+.7*deep, .30, 1.2)+.72*ramp(ny, .20, .60)*ramp(noise(.6, 41), .30, .75)+.42*(noise(.42, 42)-.5)+.20*(noise(7, 43)-.5)+.24*(noise(2.6, 44)-.5), 0, 1)
m = c.mean((0, 1)); print("mean", m.round(3)); c = c/m*.5
Image.fromarray((np.dstack([np.clip(c, 0, 1), moss])*255+.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "boulder.png"), optimize=True)
Image.fromarray((np.clip(np.dstack([nx*.5+.5, ny*.5+.5, high/DEEP]), 0, 1)*255+.5).astype(np.uint8), "RGB").save(os.path.join(OUT, "boulder_form.png"), optimize=True)
# a look at it in the evening sun
L = np.array([-.45, .62, .64]); d = np.clip(nx*L[0]+ny*L[1]+nz*L[2], 0, 1)[..., None]; v = c*2*np.array([.34, .285, .225])*(d*np.array([2.1, 1.75, 1.3])+np.array([.42, .46, .58])); g = ramp(moss, .5, .75)[..., None]; v = v*(1-g*.8)+g*.8*np.array([.13, .17, .04])*(d*2+.5)*c*2
os.makedirs(os.path.join(H, "..", "out"), exist_ok=True); Image.fromarray((np.clip(v, 0, 1)**(1/2.2)*255).astype(np.uint8)).save(os.path.join(H, "..", "out", "boulder_look.jpg"), quality=90)
