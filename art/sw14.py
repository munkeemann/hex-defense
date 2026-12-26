"""Four towers of the Tide Admiral: Conch Horn, Harpoon Skiff, Rain Drum, Eel Run; and the harpoon.
    python art/build.py sw14.py [--only=conch_horn] [--see=1,3,f.45,x:idle:1.2] [--zoom=.7]      builds; pictures: art/shots/sea_<name>_<view>.png
    python art/build.py trim_a.py --only=conch_horn --check          the parts of its six upgrades (<name>_trim below)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea import *
# ================================================================ 1 the Conch Horn
CX = V((-.04, .60, .70)); DX = V((.10, -1, -.17)).normalized()          # where the coils begin at the mouth, and the way they wind back to the tip
def whorl(u): return .555*(1-u)**.92*(1-.10*u)+.012          # how thick the coil is at u of its way back
def shell_skin(u, a): b = .5+.5*math.sin(u*47); return mix(mix(CREAM, "e0b98a", .35*b), CORAL, .95*max(0, b-.45)/.55*(1-.3*u)) if a > -.5 else mul(CREAMD, .95)
def coils(k=1.0, at=None, turns=4.2, n=66, sides=9):
    """The shell: one round coil that winds back round its own axis and grows thin."""
    s = DX.cross(UP).normalized(); w = s.cross(DX); P, R = [], []; long = 2.25
    for i in range(n+1):
        u = i/n; a = 2*math.pi*turns*u+math.radians(-60); r = whorl(u); P.append(CX+DX*(long*(1-(1-u)**1.25))+(s*math.cos(a)+w*math.sin(a))*r*.62-UP*.0); R.append(r)
    o = worm(P, R, shell_skin, sides, 0); return [o]
def spikes(rows=((.04, .26, 4), (.27, .20, 4), (.50, .12, 3))):
    out = []; s = DX.cross(UP).normalized(); w = s.cross(DX)
    for u0, h, m in rows:
        for i in range(m): a = math.radians(24+132*i/(m-1)); r = whorl(u0+.02); p = CX+DX*(2.25*(1-(1-u0)**1.25))+(s*math.cos(a)+w*math.sin(a))*r*1.42; d = (s*math.cos(a)+w*math.sin(a))-DX*.12; out.append(aim(cone(h*.42, h, (0, 0, 0), lambda q, n, h=h: mix(CREAM, CORAL, max(0, min(.75, q.z/h))), 6, bevel=0), p, d))
    return out
LIP = V((-.05, .68, .69))
def lip_ring(t, wave=0.0):
    """One ring of the flaring mouth: t = 0 where it leaves the coil, 1 at its edge."""
    rx, rz = .42+.42*t**1.5, .41+.27*t**1.4; c = LIP+V((.06*t, .78*t**.8, -.02+.02*t)); out = []
    for k in range(20): a = 2*math.pi*k/20; w = 1+wave*t*t*math.cos(5*a+1); out.append(c+V((math.cos(a)*rx*w*(1.0 if math.cos(a) < 0 else 1.04), -.10*t*math.sin(a)-.16*t*max(0, -math.sin(a)), max(-c.z+.05, math.sin(a)*rz*w))))
    return out, c
def lip():
    mb = MB(); T = (0, .2, .4, .6, .78, .92, 1); O = [lip_ring(t, .07) for t in T]; I = [[c+(p-c)*.88+V((0, .012, 0)) for p in L] for L, c in O]; rose = ("7d2f3f", "a8455a", "cf6a7c", "e88f98", "f5b2b0", "fbd0c6", "fde5d8"); shell = lambda j: mix(CREAM, CORAL, (.05, .5, .1, .55, .1, .3, .1)[j])
    for j in range(len(T)-1):
        for k in range(20):
            q = (k+1) % 20; A, B = O[j][0], O[j+1][0]; mb.face((A[k], A[q], B[q], B[k]), [shell(j), shell(j), shell(j+1), shell(j+1)], (A[k]+B[q])/2-O[j][1]); mb.face((I[j][k], I[j][q], I[j+1][q], I[j+1][k]), [rose[j], rose[j], rose[j+1], rose[j+1]], O[j][1]-(A[k]+B[q])/2+V((0, .3, 0)))
    A, B = O[-1][0], I[-1]
    for k in range(20): q = (k+1) % 20; mb.face((A[k], A[q], B[q], B[k]), "fff3e6", (0, 1, 0))
    m = O[0][1]; mb.face(I[0], "5e2030", (0, 1, 0)); return mb.obj()
def conch_horn():
    ax = line([(-.05, 1.35, 0), (-.05, .4, 0), (0, -.6, 0), (.05, -1.6, 0)], 12); foot = bed("conch_horn", .13, near_line([(-.05, 1.2, 0), (0, .2, 0), (.05, -1.55, 0)], .62, 1.05)); foot.name = "Foot"
    B = coils()+spikes()+[starfish((.62, -.35, .10), .15, CORAL, 10), limpet((-.60, -.50, .08), .08), limpet((.55, .05, .10), .07, CREAM), kelp((.42, -1.50, .04), .42, 4, 2), kelp((-.30, -1.58, .04), .30, 3, 5)]+[ball(r, p, STONE, (1.2, 1, .7), 1, .2, s) for r, p, s in ((.09, (-.66, .1, .10), 1), (.07, (-.52, -.95, .07), 2), (.06, (.60, -.85, .06), 3))]
    base = join(B, "Base"); lp = pivot(join([lip()], "Lip"), LIP); parent(lp, base); tip = CX+DX*2.25+UP*.05
    p = CX+DX*.2+UP*1.12; pn, kp = pennant(p, .46, .13, 3, base, T=4.0, c=TEALL, trim=TEAL, ang=-150)
    empty("Muzzle", (-.05, 1.35, .72), base)
    L = coral((.70, .52, .06), .34, CORAL, 3, 3, (.3, .2, 0))+coral((-.80, .62, .06), .30, CORALL, 5, 3, (-.4, .1, 0)); s = DX.cross(UP).normalized(); w = s.cross(DX)
    def girdle(u, c, r=.03, kind="vc", k=1.50): q = CX+DX*(2.25*(1-(1-u)**1.25)); R = whorl(u)*k; return tube([q+(s*math.cos(a)+w*math.sin(a))*R for a in (2*math.pi*i/16 for i in range(17))], [r]*17, c, 5, kind)
    L += [girdle(.17, ROPE[0], .034), girdle(.185, ROPE[1], .030)]+[limpet(CX+DX*(2.25*(1-(1-u)**1.25))+(s*math.cos(a)+w*math.sin(a))*whorl(u)*1.40, .075, "e9dfc8", s*math.cos(a)+w*math.sin(a)) for u, a in ((.10, 2.6), (.12, 2.9), (.33, .5), (.36, 2.5), (.09, .35))]
    l2 = join(L, "Lv2"); parent(l2, base)
    L = [girdle(u, "gold", .036, "metal", k) for u, k in ((.02, 1.52), (.24, 1.50), (.42, 1.48), (.60, 1.5))]+[pearl(.15, tip+DX*.06+UP*.08), aim(lathe([(.09, 0), (.14, .05), (.12, .08)], color="gold", sides=8, bevel=0, kind="metal"), tip-DX*.05+UP*.04, UP)]
    l3 = join(L, "Lv3"); parent(l3, base)
    T = 1.4; idle = {base: {"scale": [(0, 1), (2, (1.012, 1.004, 1.012)), (4, 1)]}, lp: {"scale": [(0, 1), (1.2, 1.02), (2.6, .99), (4, 1)]}, **kp}
    fire = {base: {"scale": soft([(0, 1), (.30, 1.06), (.44, .985), (.50, 1.03), (.8, 1), (T, 1)], T), "rot": soft([(0, (0, 0, 0)), (.33, (5, 0, 0)), (.45, (-3, 0, 0)), (.62, (1, 0, 0)), (.9, (0, 0, 0)), (T, (0, 0, 0))], T), "loc": soft([(0, (0, 0, 0)), (.42, (0, 0, 0)), (.50, (0, -.08, 0)), (T, (0, 0, 0))], T)}, lp: {"scale": soft([(0, 1), (.33, .90), (.45, (1.14, 1.05, 1.14)), (.55, .98), (.64, 1.07), (.74, .99), (.85, 1.03), (1.0, 1), (T, 1)], T, 1)}, **{o: {"rot": [(T*k/8, v) for k, (_, v) in enumerate(kp[o]["rot"])]} for o in kp}}
    built("conch_horn", idle, fire, T)
def ring_at(t, k, c, r=.05, kind="vc", wave=.07, sides=6):
    L, m = lip_ring(t, wave); P = [m+(p-m)*k for p in L]; return tube(P+[P[0]], [r]*21, c, sides, kind)
def conch_horn_trim(T):
    m = {}; mb = MB(); A, c = lip_ring(1, .07); L = lip_ring(.94, .07)[0]
    m["A1_Lip"] = [pearl(.062, c+(p-c)*1.03+V((0, .01, 0))) for p in A[::1] if p.z > .12]
    for k in range(40):
        a = 2*math.pi*k/40; g = lambda a, r: c+V((math.cos(a)*.93*r, .02+.16*(r-1), max(-c.z+.04, math.sin(a)*.71*r))); h = lambda a: 1.17+.055*math.cos(10*a); b = a+2*math.pi/40
        for o in (1, -1): mb.face((g(a, .97)+V((0, .015*o, 0)), g(b, .97)+V((0, .015*o, 0)), g(b, h(b))+V((0, .015*o, 0)), g(a, h(a))+V((0, .015*o, 0))), [CORAL, CORAL, CORALL, CORALL], (0, o, 0))
    m["B1_Lip"] = [mb.obj()]
    m["A2"] = [lathe([(.12, 0), (.20, .10), (.23, .20), (.20, .21), (.17, .15), (0, .14)], (.66, 1.52, .05), lambda q, n: mul("5f8fb8", 1.1 if n.z > 0 else .8), 9, bevel=0)]+[place(o, (.66, 1.52, .20)) for o in [lathe([(.17, 0), (0, .02)], color="e6f7f5", sides=9, bevel=0)]]+[crystal(.05, h, p, d, 5, seed=i, lo="cfe4ea", hi="ffffff") for i, (h, p, d) in enumerate(((.20, (-.78, 1.18, .05), (-.3, .1, 1)), (.15, (-.66, 1.32, .05), (.1, .4, 1)), (.13, (-.86, 1.02, .05), (-.5, -.1, 1)), (.12, (.80, 1.16, .05), (.4, 0, 1))))]
    g = CX+DX*.22+UP*1.06+V((.38, 0, 0)); m["B2"] = [ball(.12, g, "ffffff", (.8, 1.5, .85), 2), ball(.075, g+V((0, .17, .10)), "ffffff", detail=2), aim(cone(.026, .10, (0, 0, 0), "f0a83a", 5, bevel=0), g+V((0, .22, .095)), (0, 1, -.25))]+[ball(.013, g+V((x, .215, .125)), "22262e", detail=1) for x in (-.045, .045)]+[place(ball(.11, (0, 0, 0), "9fb0bd", (.28, 1.45, .55), 1), g+V((x, -.05, .02)), (0, 0, -x*60)) for x in (-.09, .09)]+[aim(cone(.06, .15, (0, 0, 0), "5a6773", 4, bevel=0), g+V((0, -.13, 0)), (0, -1, .05))]+[tube([g+V((x, .0, -.08)), g+V((x*.8, .01, -.22))], .011, "f0a83a", 4) for x in (-.03, .03)]
    # A3: a second, small conch on its back
    old = [worm([V((0, 0, 0))+V((math.cos(a)*r*.6, -.62*(1-(1-u)**1.25), math.sin(a)*r*.6+0)) for u, a, r in ((i/30, 2*math.pi*3*i/30, .17*(1-i/30)+.006) for i in range(31))], [.17*(1-i/30)+.006 for i in range(31)], lambda u, a: mix("f7d8c8", CORAL, .4+.4*math.sin(u*40)), 7, 0), lathe([(.13, 0), (.17, .08), (.27, .17), (.24, .17), (.12, .05), (0, .03)], (0, .04, 0), lambda q, n: col("e88f98") if n.z > .2 else col(CREAM), 12, (-90, 0, 0), 0)]
    m["A3"] = put(old, CX+DX*.78+UP*.86, (-6, 0, 24)); t = CX+DX*2.2; m["B3"] = [tube([t+V((0, .02, -.02)), t+V((0, -.06, 1.05))], [.022, .016], lit(DRIFTL), 6), ball(.035, t+V((0, -.06, 1.07)), "gold", detail=1, kind="metal")]
    f = MB(); a = t+V((0, -.06, .62)); W = [a+V((.34*i/6, 0, .03*math.sin(i*1.1))) +V((0, .045*math.sin(i*1.3), 0)) for i in range(7)]
    for i in range(6):
        for o in (1, -1): f.face((W[i], W[i+1], W[i+1]+UP*(.36-.0*i), W[i]+UP*.36), [TEAL, TEALL, TEALL, TEAL] if i % 2 else [TEALL, TEAL, TEAL, TEALL], (0, o, 0))
    r = a+V((.17, 0, .19)); s = MB()
    for o in (1, -1): s.face([r+V((x, .062*o, z)) for x, z in ((0, .09), (.13, .0), (.05, -.03), (0, -.13), (-.05, -.03), (-.13, 0))], "e8eef2", (0, o, 0))
    m["B3"] += [f.obj(), s.obj("metal")]; return m
# ================================================================ 2 the Harpoon Skiff
KEEL = .22; HALF = 2.32
def hull(t, k):
    """A point of the boat's side: t = -1 stern .. 1 bow, k = 0 keel .. 1 rim."""
    w = .60*max(0, 1-abs(t)**2.6)**.75+.02; rise = .34*abs(t)**3.2; s = (k**.62); return V((w*s, HALF*t*(1+.02*k), KEEL+rise*(1-.35*k)+(.56+.20*abs(t)**2.5)*k**1.15))
def boat():
    mb = MB(); N = 24; rows = 6; out = []; R = random.Random(12); side = lambda s, t, k, o=0.0: (lambda p: V(((p.x+o)*s, p.y, p.z)))(hull(t, k)); lapped = lambda j, k: .028*(k*rows-j)
    for j in range(rows):
        k0, k1 = j/rows, (j+1)/rows; paint_ = (None, SEA, None, None, None, "f0e4c6")[j]
        for s in (1, -1):
            cut_ = (j*2+(s > 0)) % 4; c = None
            for i in range(N):
                a, b = -1+2*i/N, -1+2*(i+1)/N
                if c is None or (i+cut_) % 4 == 0: w = tone((DRIFTD, DRIFT, DRIFTL, "a07a52", "8f6c48")[R.randrange(5)] if j else DRIFTD, .08, 1.0, R); c = mix(w, paint_, R.choice((.95, .9, .8, .35))) if paint_ else w; first = True
                else: first = False
                wet = max(0, 1-j*.8)*.35; e = mix(c, "4d6a45", wet); mb.face([side(s, a, k0), side(s, b, k0), side(s, b, k1, .028), side(s, a, k1, .028)], [mul(e, .74), mul(e, .74), mul(e, 1.12), mul(e, 1.12)], (s, 0, .1))
                G = lambda t, k, o=.006: side(s, t, k, lapped(j, k)+o); d = b-a
                if first and 0 < i < N-1: mb.face([G(a, k0+.01), G(a+.012, k0+.01), G(a+.012, k1-.01), G(a, k1-.01)], mul(DRIFTD, .45), (s, 0, .1)); [mb.face([G(a+q, k0+z*(k1-k0)), G(a+q+.012, k0+z*(k1-k0)), G(a+q+.006, k0+(z+.14)*(k1-k0))], "caa050", (s, 0, .1)) for q in (-.030, .024) for z in (.25, .65)]
                if 1 < i < N-2:          # the grain: a dark cut with a light lip
                    for z in (.30, .62): z += R.uniform(-.08, .08); u, v = a+d*R.uniform(0, .3), a+d*R.uniform(.7, 1.0); m = (u+v)/2; K_ = lambda q: k0+q*(k1-k0); mb.face([G(u, K_(z)), G(m, K_(z-.045)), G(v, K_(z)), G(m, K_(z+.045))], mul(c, .55), (s, 0, .1)); mb.face([G(u, K_(z)), G(m, K_(z+.045)), G(v, K_(z)), G(m, K_(z+.12))], mul(c, 1.35), (s, 0, .1))
                p = [hull(a, k0), hull(b, k0), hull(b, k1), hull(a, k1)]; p = [V((max(0, x.x-.03)*s, x.y, x.z+.015)) for x in p]; w_ = mul(mix(w, "b08a5c", .45), .72+.34*k0); mb.face(p, [mul(w_, .70), mul(w_, .70), mul(w_, 1.12), mul(w_, 1.12)], (-s, 0, .4))
                I_ = lambda t, k: (lambda x: V((max(0, x.x-.036)*s, x.y, x.z+.018)))(hull(t, k)); z = R.uniform(.35, .7); u, v, m = a+d*.1, a+d*.95, (a+b)/2; mb.face([I_(u, k0+z/rows), I_(m, k0+(z-.10)/rows), I_(v, k0+z/rows), I_(m, k0+(z+.06)/rows)], mul(w_, .5), (-s, 0, .4))
                if first: mb.face([I_(a, k0), I_(a+.010, k0), I_(a+.010, k1), I_(a, k1)], mul(DRIFTD, .4), (-s, 0, .4))
    for s in (1, -1):          # a board put on later, ribs inside, barnacles low down, an eye painted on the bow
        q = lambda t, k, o=.05: side(s, t, k, o); t0 = -.42 if s > 0 else .18; mb.face([q(t0, .42), q(t0+.20, .40), q(t0+.21, .66), q(t0+.01, .69)], ["c49a62", "b58a54", "d2aa72", "d2aa72"], (s, 0, .1)); out += [ball(.014, q(t0+x, z, .058), "iron", detail=1, kind="metal") for x, z in ((.02, .46), (.18, .44), (.03, .65), (.19, .62))]
        R2 = random.Random(5+s); out += [limpet(q(t, k, .02), r, CREAM if i % 2 else "b9b4a4", (s, 0, .1)) for i, (t, k, r) in enumerate((R2.uniform(-.7, .7), R2.uniform(.10, .36), R2.uniform(.030, .052)) for _ in range(16))]
        for t in (-.78, -.52, -.12, .12, .36, .60): out.append(tube([V((s*(hull(t, k).x-.045), hull(t, k).y, hull(t, k).z+.01)) for k in (.12, .4, .7, .98)], [.026]*4, lit(DRIFTL, 1.1, .8), 4))
        e = q(.80, .72, .035); n_ = V((s, .55, .1)).normalized(); out += [aim(lathe([(.105, 0), (.095, .012), (0, .014)], color="f7efd8", sides=10, bevel=0), e, n_), aim(lathe([(.058, .014), (0, .020)], color="e09a2e", sides=8, bevel=0), e, n_), aim(lathe([(.030, .020), (0, .026)], color="1c2430", sides=7, bevel=0), e, n_)]
    out.append(mb.obj())
    for s in (1, -1): out.append(tube([V((s*(hull(t, 1).x+.02), hull(t, 1).y, hull(t, 1).z)) for t in (-1+2*i/16 for i in range(17))], [.044]*17, lit(SEAL, 1.2, .85), 6))
    out.append(tube([(0, HALF*.93, .34), (0, HALF*1.0, .70), (0, HALF*1.015, 1.12), (0, HALF*.965, 1.30), (0, HALF*.90, 1.27)], [.062, .066, .056, .046, .03], lit(DRIFT), 7)); out.append(tube([(0, -HALF*.93, .34), (0, -HALF*1.0, .72), (0, -HALF*1.005, 1.06)], [.06, .06, .035], lit(DRIFT), 7))
    for y in (-.05, -1.10): w = hull(y/HALF, .72).x; out.append(place(plank(2*w-.04, .24, .05, DRIFTL, 1, 1, 3), (0, y, KEEL+.44)))
    fl = MB(); Y = [-1.75+3.7*i/10 for i in range(11)]
    for i, (a, b) in enumerate(zip(Y, Y[1:])):          # boards across the bottom, dark gaps, grain
        w0, w1 = hull(a/HALF, .16).x, hull(b/HALF, .16).x; c = tone(("a8855c", DRIFT, DRIFTL)[i % 3], .08); z = KEEL+.10; fl.face([(-w0, a, z), (w0, a, z), (w1, b, z), (-w1, b, z)], c, UP); fl.face([(-w1, b-.035, z+.004), (w1, b-.035, z+.004), (w1, b, z+.004), (-w1, b, z+.004)], mul(DRIFTD, .5), UP)
        for q in (.08, .20, .29): x = R.uniform(-.5, .1)*w0; l = w0*R.uniform(.5, .9); fl.face([(x, a+q, z+.005), (x+l/2, a+q-.012, z+.005), (x+l, a+q, z+.005), (x+l/2, a+q+.012, z+.005)], mul(c, .55), UP)
    out.append(fl.obj())
    out += [torus(.058, .017, (0, HALF*1.005, .60+.05*i), ROPE[i % 2], (0, 0, 0), 10, 5, "vc") for i in range(5)]+[torus(.060, .017, (0, -HALF*1.0, .60+.05*i), ROPE[i % 2], (0, 0, 0), 10, 5, "vc") for i in range(4)]+[ball(.050, (s*.52, y, hull(y/HALF, 1).z+.05), BRONZE, (1, 1.6, .8), 1, kind="metal") for s in (1, -1) for y in (.42, -.48)]
    for s in (1, -1): k = V((s*(hull(.02, 1).x+.10), .05, hull(.02, 1).z-.06)); out += [tube([k+UP*.10-V((s*.09, 0, 0)), k+UP*.02], [.016]*2, ROPE[0], 4)]+[torus(.085, .040, k-UP*.10, ROPE[1], (0, 90, 0), 11, 6, "vc")]          # rope rings that keep the side from the quay
    return out
def harpoon_(k=1.0, head=CREAMD, r=.020):
    """Along +Y, held in its middle."""
    b = [tube([(0, -.55*k, 0), (0, .52*k, 0)], [r*.8, r], lit("d8b27a", 1.15, .8), 6), aim(lathe([(.012, 0), (.055*k, .03), (.028*k, .12), (0, .30*k)], color=lambda q, n: mul(head, 1.2 if n.z > .2 else .85), sides=6, bevel=0, kind="metal"), (0, .50*k, 0), (0, 1, 0))]
    b += [aim(cone(.018*k, .12*k, (0, 0, 0), head, 4, bevel=0, kind="metal"), (s*.035*k, .56*k, 0), (s*.8, -.8, 0)) for s in (1, -1)]+[torus(.034*k, .011, (0, -.10*k, 0), ROPE[0], (90, 0, 0), 8, 4, "vc"), torus(.034*k, .011, (0, -.07*k, 0), ROPE[1], (90, 0, 0), 8, 4, "vc")]; return b
def harpoon_skiff():
    S = "harpoon_skiff"; foot = bed(S, .06, near_line([(0, 2.1, 0), (0, -2.1, 0)], .55, .95), c=(SANDW, SANDW, SAND), rough=.03); F = [foot]
    F += [beam((s*.42, -2.42, .11), (s*.42, 2.42, .11), .13, .15, DRIFTD, UP, 3, True, 3+s) for s in (-1, 1)]+[rail((-.66, y, .07), (.66, y, .07), .10, .07, DRIFT, i) for i, y in enumerate((-2.2, -1.5, -.75, 0, .75, 1.5, 2.2))]
    foot = join(F, "Foot"); B = []
    for i, y in enumerate((-1.75, -.85, .05, .95, 1.8)): B += [tube([(-.60, y, .205), (.60, y, .205)], [.055, .055], lit(DRIFTL, 1.15, .8), 8)]
    B += [kelp((.72, .82, .04), .30, 3, 3), kelp((-.70, -.92, .04), .34, 4, 4), starfish((-.68, .75, .07), .13), limpet((.70, -.62, .07), .08), limpet((.62, -1.95, .06), .07, CREAM), starfish((.66, 1.85, .06), .10, CORALL, 20)]; base = join(B, "Base")
    bt = boat()
    # in the boat: oars, net, cork float, a rack with the next harpoons
    bt += [tube([(s*.20, -1.75, .52+.02*s), (s*.24, .55, .74)], [.022, .022], lit(DRIFTL), 5) for s in (1, -1)]+[place(cbox((.13, .42, .025), (0, 0, 0), SEAL if s > 0 else CORAL, ch=.01), (s*.19, -1.80, .53), (4, 0, 0)) for s in (1, -1)]
    net = MB(); 
    bt += [ball(.20, (.02, -1.52, .50), lambda q, n: mix("6f8f86", KELPL, .5+.5*noise.noise(q*14)), (1.3, .9, .55), 2, .25, 4)]+[tube([(.02+.275*math.cos(a)*math.cos(q), -1.52+.19*math.sin(a)*math.cos(q), .50+.125*math.sin(q)) for q in (math.radians(12*j) for j in range(16))], [.011]*16, ROPE[1], 4) for a in (math.radians(30*i) for i in range(6))]+[ball(.055, (.02+.2*math.cos(a), -1.52+.13*math.sin(a), .56), c, detail=1) for a, c in ((.4, CORAL), (2.2, "f2e6c8"), (4.0, CORAL))]
    bt += [cbox((.05, .30, .62), (0, -HALF*1.0-.12, .28), DRIFTD, ch=.012), tube([(0, -HALF*1.0-.05, .93), (0, -HALF*.72, 1.00)], [.024, .020], lit(DRIFTL), 5)]
    bt += put(harpoon_(.95, CREAMD), (-.34, 1.10, .80), (4, 0, 3))
    boat_ = pivot(join(bt, "Boat"), (0, 0, KEEL)); parent(boat_, base)
    # the drum the line runs from
    d0 = V((0, .56, .66)); D = [aim(lathe([(.19, 0), (.19, .03), (.12, .035), (.12, .33), (.19, .335), (.19, .37)], color=lambda q, n: mul(DRIFTL, 1.1 if n.z > .3 else .85), sides=10, bevel=0), d0-V((.185, 0, 0)), (1, 0, 0))]+[aim(torus(.137, .021, (0, 0, 0), ROPE[i % 2], (0, 0, 0), 12, 5, "vc"), d0+V((-.13+.043*i, 0, 0)), (1, 0, 0)) for i in range(7)]+[tube([d0+V((.185, 0, 0)), d0+V((.27, 0, 0)), d0+V((.27, .10, 0))], [.018]*3, "iron", 5, "metal")]
    drum = pivot(join(D, "Drum"), d0); parent(drum, boat_)
    fr = join([cbox((.05, .16, .42), (s*.225, .56, .30), DRIFTD, ch=.01) for s in (1, -1)], "Stand"); parent(fr, boat_)
    # the hunter: he stands in the bow on the coil of his tail
    O, W = mer("Head", (0, 1.40, .40), 0, boat_, 1.55, coat=SEAD, hair="d8dfe0", hands=((-.12, .27, .36), (.24, -.02, .62)), curl=-1); h = W((.24, -.02, .62))
    hp = pivot(join(put(harpoon_(1.0, CREAMD), h+V((0, .18, 0)), (6, 0, 0)), "Harpoon"), h); parent(hp, O["R"])
    x = join(put(scallop(.17, (CREAM, SEAL), 5, .06), W((-.17, 0, .50)), (0, -50, 90)), "Guard"); parent(x, O["Body"])
    pn, kp = pennant((0, -HALF*1.005, 1.42), .46, .17, 3, boat_, T=3.0, c=SEA, trim="f0f4f6", ang=-70); pole = join([tube([(0, -HALF*1.005, 1.0), (0, -HALF*1.005, 1.52)], [.02, .015], lit(DRIFTL), 5)], "Pole"); parent(pole, boat_); empty("Muzzle", h+V((0, .55, .06)), O["R"])
    L = [tube([V((s*(hull(t, .80).x+.05), hull(t, .8).y, hull(t, .8).z-.05*abs(math.sin(t*9)))) for t in (-.8+1.6*i/18 for i in range(19))], [.020]*19, ROPE[0], 5) for s in (1, -1)]
    for s in (1, -1):
        for t in (-.55, -.15, .25, .6): q = hull(t, .62); L += [place(ball(.085, (0, 0, 0), (CORAL if (t > -.3) == (s > 0) else "f2e6c8"), (.75, 1, 1.15), 2), (s*(q.x+.09), q.y, q.z))]
    l2 = join(L, "Lv2"); parent(l2, boat_)
    L = [tube([V((s*(hull(t, 1).x+.03), hull(t, 1).y, hull(t, 1).z+.035)) for t in (-1+2*i/14 for i in range(15))], [.026]*15, "gold", 5, "metal") for s in (1, -1)]+[ball(.085, (0, HALF*.885, 1.27), "gold", (.8, 1.2, .9), 2, kind="metal"), aim(cone(.05, .16, (0, 0, 0), "gold", 6, bevel=0, kind="metal"), (0, HALF*.91, 1.27), (0, 1, -.1))]+[pearl(.075, (0, -HALF*1.005, 1.56))]+put(scallop(.30, (CREAM, "gold"), 7, .08), (0, -2.02, .92), (-14, 0, 0))
    l3 = join(L, "Lv3"); parent(l3, boat_)
    T = 2.3; TI = 3.0; idle = {boat_: {"rot": soft([(0, (0, -1, 0)), (1.5, (0, 1, 0)), (3, (0, -1, 0))], TI, 3)}, O["R"]: {"rot": soft([(0, (0, 0, 0)), (.8, (5, 0, 0)), (1.5, (0, 0, 0)), (2.3, (5, 0, 0)), (3, (0, 0, 0))], TI, 3)}, O["Skull"]: {"rot": soft([(0, (0, 0, 0)), (.7, (0, 0, 18)), (1.4, (0, 0, 18)), (1.9, (0, 0, -14)), (2.6, (0, 0, -14)), (3, (0, 0, 0))], TI, 3)}, **kp}
    fire = {boat_: {"loc": soft([(0, (0, 0, 0)), (.22, (0, 0, 0)), (.32, (0, -.06, 0)), (.6, (0, -.02, 0)), (.85, (0, .06, 0)), (1.0, (0, .0, 0)), (1.12, (0, .06, 0)), (1.25, (0, 0, 0)), (1.36, (0, .06, 0)), (1.7, (0, 0, 0)), (T, (0, 0, 0))], T)},
        O["R"]: {"rot": soft([(0, (0, 0, 0)), (.14, (-38, 0, 0)), (.25, (62, 0, 0)), (.40, (78, 0, 0)), (.62, (20, 0, 0)), (.8, (30, 0, 0)), (.95, (-18, 0, 0)), (1.05, (28, 0, 0)), (1.2, (-18, 0, 0)), (1.3, (28, 0, 0)), (1.45, (-16, 0, 0)), (1.8, (0, 0, 0)), (T, (0, 0, 0))], T, 1)},
        O["L"]: {"rot": soft([(0, (0, 0, 0)), (.14, (24, 0, 0)), (.25, (-26, 0, 0)), (.8, (-10, 0, 0)), (.95, (22, 0, 0)), (1.05, (-12, 0, 0)), (1.2, (22, 0, 0)), (1.3, (-12, 0, 0)), (1.45, (18, 0, 0)), (1.8, (0, 0, 0)), (T, (0, 0, 0))], T, 1)},
        O["Skull"]: {"rot": soft([(0, (0, 0, 0)), (.14, (8, 0, 0)), (.25, (-10, 0, 0)), (.9, (4, 0, 0)), (1.6, (0, 0, 12)), (T, (0, 0, 0))], T)},
        hp: {"scale": [(0, 1), (.24, 1), (.25, .001), (1.85, .001), (1.95, 1), (T, 1)]}, drum: {"rot": [(0, (0, 0, 0)), (.25, (0, 0, 0)), (.33, (-150, 0, 0)), (.42, (-300, 0, 0)), (.8, (-300, 0, 0)), (1.0, (-200, 0, 0)), (1.2, (-100, 0, 0)), (1.45, (0, 0, 0)), (T, (0, 0, 0))]}, **{o: {"rot": [(T*k/8, v) for k, (_, v) in enumerate(kp[o]["rot"])]} for o in kp}}
    built(S, idle, fire, T, TI)
def proj_harpoon():
    # as the spear in the air: it flies along +Y of the model, north
    join(harpoon_(1.0, CREAMD), "Harpoon"); shade_scene(ao=.2, ground=False); export("towers", "proj_harpoon")
def harpoon_skiff_trim(T):
    m = {}; IR = "8b95a6"
    m["A1_Boat"] = [rail((-.42, 1.33, .72), (-.42, 1.02, .72), .05, .05, DRIFTD, 1)]+put(harpoon_(1.15, IR, .034), (.40, .95, .88), (3, 0, -3))+put(harpoon_(1.15, IR, .034), (.47, .90, .96), (3, 0, -4))
    m["B1_Boat"] = [torus(.17, .035, (0, -.36, .42+.055*i), ROPE[i % 2], (0, 0, 40*i), 13, 6, "vc") for i in range(5)]
    h = T["Harpoon"].matrix_world.translation; d = V((0, math.cos(math.radians(6)), math.sin(math.radians(6)))); q = h+V((0, .18, 0))+d*.60
    m["A2_Harpoon"] = [aim(lathe([(.03, -.03), (.085, .02), (.04, .14), (0, .34)], color=lit(CORAL, 1.25, .8), sides=6, bevel=0), q, d)]+[aim(cone(.030, .17, (0, 0, 0), CORALL, 4, bevel=0), q+V((s*.06, .02, 0)), V((s*.9, -.8, 0))) for s in (1, -1)]+[aim(cone(.030, .17, (0, 0, 0), CORALL, 4, bevel=0), q+V((0, .02, s*.05)), V((0, -.8, s*.9))) for s in (1, -1)]
    a = V((-.10, 2.28, .98)); L = [tube([a, a+V((-.24, .02, .34)), a+V((-.28, .05, .62)), a+V((-.12, .10, .80)), a+V((-.02, .13, .72))], [.026, .024, .022, .018, .012], BRONZE, 6, "metal")]; b = a+V((-.02, .13, .60)); L += [ball(.105, b, TEALL, (1, 1, 1.15), 2, kind="glow_mana"), torus(.10, .014, b+UP*.02, BRONZE, (0, 0, 0), 10, 4), torus(.10, .014, b, BRONZE, (90, 0, 0), 10, 4), lathe([(.07, 0), (.05, .04), (0, .07)], b+UP*.10, BRONZE, 8, bevel=0, kind="metal")]; m["B2_Boat"] = L
    old = set(bpy.data.objects); par = empty("_p"); O, W = mer("Two", (0, -.02, .66), 0, par, 1.12, tail=(SEA, SEAL), coat=TEALD, hair="3a2b46", hands=((-.12, .24, .34), (.23, .02, .60)), curl=1, hold=lambda s: put(harpoon_(.9, CREAMD), (0, .12, 0), (6, 0, 0)) if s > 0 else [])
    bpy.context.view_layer.update(); L = [o for o in bpy.data.objects if o not in old and o.type == "MESH"]
    for o in L: w = o.matrix_world.copy(); o.parent = None; o.data.transform(w); o.matrix_world = Matrix.Identity(4)
    bpy.data.objects.remove(par); m["A3_Boat"] = L
    w = V((0, -1.12, .80)); m["B3_Boat"] = [aim(lathe([(.24, 0), (.24, .04), (.15, .05), (.15, .40), (.24, .41), (.24, .45)], color=lambda q, n: mul("d9a94e", 1.15 if n.z > .3 else .85), sides=12, bevel=0, kind="metal"), w-V((.225, 0, 0)), (1, 0, 0))]+[aim(torus(.17, .024, (0, 0, 0), ROPE[i % 2], (0, 0, 0), 12, 5, "vc"), w+V((-.135+.054*i, 0, 0)), (1, 0, 0)) for i in range(6)]+[cbox((.05, .34, .50), (s*.27, -1.12, .44), BRONZE, ch=.012, kind="metal") for s in (1, -1)]+[tube([w+V((.29, 0, 0)), w+V((.29, .0, .22)), w+V((.40, 0, .22))], [.022]*3, "d9a94e", 6, "metal"), tube([w+V((-.29, 0, 0)), w+V((-.29, .0, -.18)), w+V((-.40, 0, -.18))], [.022]*3, "d9a94e", 6, "metal"), tube([w+V((0, .16, .06)), (0, -.4, .80), (0, .10, .82), (0, .34, .80)], [.018]*4, ROPE[0], 5)]
    return m
# ================================================================ 3 the Rain Drum
def rain_drum():
    S = "rain_drum"; shapes.CELLS.setdefault(S, [(0, 0)]); F = [bed(S, .06, near_line([(0, 0, 0), (0, .01, 0)], .82, .98), c=(SANDW, SANDW, SAND), rough=.03, edge=.2)]
    PEG = [hex_r(60*i, .86) if False else V((.86*math.cos(math.radians(60*i)), .86*math.sin(math.radians(60*i)), 0)) for i in range(6)]
    for i, p in enumerate(PEG): d = p.normalized(); F += [tube([p-d*.02, p+d*.02+UP*.17, p-d*.02+UP*.25], [.045, .038, .026], lit("e6dcc0"), 6), tube([p+d*.01+UP*.15, d*.795+UP*.72], [.017, .017], ROPE[0], 5), torus(.050, .014, p+d*.012+UP*.145, ROPE[1], (0, 0, 0), 8, 4, "vc")]
    F += [ball(r, p, STONE, (1.2, 1, .7), 1, .2, s) for r, p, s in ((.075, (.60, .58, .05), 1), (.06, (-.62, .55, .04), 2), (.07, (.05, -.80, .04), 3))]; foot = join(F, "Foot")
    # the bowl: staves of driftwood
    mb = MB(); N = 18; Z = [(.40, .03), (.62, .16), (.735, .38), (.775, .60), (.79, .76)]
    for i in range(N):
        c = tone(("7a5b3c", "94714a", mix(TEALD, DRIFT, .35), "86643f")[(i*5) % 4], .10)          # old staves, here and there one with its paint left
        for (r0, z0), (r1, z1) in zip(Z, Z[1:]):
            g = lambda r, a, z: V((r*math.cos(a), r*math.sin(a), z)); a, b = 2*math.pi*(i+.03)/N, 2*math.pi*(i+.97)/N; m_ = (a+b)/2; e = [mul(c, .7+.5*z0), mul(c, .7+.5*z0), mul(c, .7+.6*z1), mul(c, .7+.6*z1)]; mb.face((g(r0, a, z0), g(r0*1.012, m_, z0), g(r1*1.012, m_, z1), g(r1, a, z1)), e, g(1, m_, 0)); mb.face((g(r0*1.012, m_, z0), g(r0, b, z0), g(r1, b, z1), g(r1*1.012, m_, z1)), [mul(x, .93) for x in e], g(1, m_, 0))
    R1 = random.Random(8); wall_ = lambda a, z, o=.014: (lambda r: V((r*math.cos(a), r*math.sin(a), z)))(float(smooth([(z0, r0) for r0, z0 in Z], z)[0])*1.004+o); gr = MB()
    for i in range(N):
        for q in (.32, .66):
            a = 2*math.pi*(i+q+R1.uniform(-.08, .08))/N; z = R1.uniform(.10, .30); l = R1.uniform(.16, .30); [gr.face([wall_(a, z), wall_(a+t0, z+l/2), wall_(a, z+l), wall_(a+t1, z+l/2)], c, wall_(a, z, 1)) for t0, t1, c in ((-.014, .014, "3d2b1c"), (.014, .040, "c39a68"))]
    lace = [wall_(2*math.pi*(i+.5*(j % 2))/18, .31 if j % 2 else .63, .030) for i in range(18) for j in (0, 1)]          # a cord in a zigzag from hoop to hoop
    B = [gr.obj(), tube(lace+[lace[0]], [.016]*37, ROPE[0], 4)]+crust(lambda x, b, k: V((wall_(b, x, 0).x*k, wall_(b, x, 0).y*k, x)), .16, 4.2, 7, .055, 2)+crust(lambda x, b, k: V((wall_(b, x, 0).x*k, wall_(b, x, 0).y*k, x)), .14, 5.6, 5, .045, 5)+[mb.obj(), lathe([(r*.985, z) for r, z in Z], (0, 0, 0), mul(DRIFTD, .6), 18, bevel=0), hoop(.70, .27, .05, 18, 9, BRONZE, .02), hoop(.782, .66, .045, 18, 9, BRONZE, .02)]; base = join(B, "Base")
    # the skin: a ray's back, its edge drawn down in six points
    sk = MB(); SK, SKL, SKD = "cfc3b4", "efe6d2", "8d7f86"; n = 24; dish = lambda r: .84-.03*(1-(r/.80)**2)
    R = [0, .28, .52, .70, .815]
    for j in range(4):
        for i in range(n):
            a, b = 2*math.pi*i/n, 2*math.pi*(i+1)/n; g = lambda r, t: V((r*math.cos(t), r*math.sin(t), dish(min(r, .8)))); sh = [mix(SKD, SKL, x) for x in (.35, .95, .75, .55, .40)]; sk.face((g(R[j], a), g(R[j], b), g(R[j+1], b), g(R[j+1], a)), [sh[j], sh[j], sh[j+1], sh[j+1]], UP)
    for i in range(n):
        lo = lambda t: .66-.0*t+(.10*(1-abs(math.cos(3*t))**.5) if False else .16*abs(math.sin(3*t))**.8); g = lambda t, k: V(((.815+.012*k)*math.cos(t), (.815+.012*k)*math.sin(t), .84-.02 if k == 0 else min(.80, lo(t)-.02))); a, b = 2*math.pi*i/n, 2*math.pi*(i+1)/n; sk.face((g(a, 0), g(b, 0), g(b, 1), g(a, 1)), [mix(SKD, SKL, .4)]*2+[SKD]*2, V((math.cos((a+b)/2), math.sin((a+b)/2), .2)))
    for p in PEG:          # the six points it is drawn down in
        d = p.normalized(); s = V((-d.y, d.x, 0)); q = p+UP*.24; a, b, m_ = d*.77+s*.27+UP*.82, d*.77-s*.27+UP*.82, d*.835+UP*.815
        for u, v in ((a, m_), (m_, b)): sk.face((u, v, q), [mix(SKD, SKL, .8), mix(SKD, SKL, .9), SKD], d+UP*.4); sk.face((u, v, q), mul(SKD, .7), -d-UP*.4)
    pa = MB(); g = lambda r, t, z=.004: V((r*math.cos(t), r*math.sin(t), dish(min(r, .8))+z))          # painted on it: a ring of waves, a red rim worn thin, the middle dark from the mallets
    for i in range(36):
        a, b = 2*math.pi*i/36, 2*math.pi*(i+1)/36; o = V((0, 0, 1))
        if i % 9 != 4: pa.face((g(.715, a), g(.715, b), g(.765, b), g(.765, a)), [CORALD, CORALD, CORAL, CORAL] if i % 5 else mix(CORAL, SKL, .55), o)
    for i in range(12):
        a = 2*math.pi*i/12; w = 2*math.pi/12; c = (SEA, TEAL)[i % 2]; W1 = [g(.52, a), g(.52, a+w), g(.60, a+w*.98), g(.675, a+w*.62), g(.665, a+w*.36), g(.615, a+w*.40), g(.60, a+w*.55), g(.575, a+w*.30)]
        for x, y in zip(W1[1:], W1[2:]): pa.face((W1[0], x, y), [mul(c, .85), c, mix(c, "ffffff", .12)], o)
    for i in range(16):
        a, b = 2*math.pi*i/16, 2*math.pi*(i+1)/16; h = lambda t: .20+.022*math.sin(t*5); pa.face((g(0, 0), g(h(a), a), g(h(b), b)), [mix(SKD, SK, .1), mix(SKD, SK, .85), mix(SKD, SK, .85)], o)
    K = [sk.obj(), pa.obj()]+[ball(.020, V((.806*math.cos(t), .806*math.sin(t), .835)), "e0b04c", detail=1, kind="metal") for t in (2*math.pi*(i+.5)/24 for i in range(24))]+[gash(lambda x, b, k: g(x, b, .006), [(.30+.18*t, 3.6+.35*t) for t in (0, .3, .6, 1)], .013, "7a6a68", "f6efe0"), tube([g(.33, 3.70, .012), g(.36, 3.62, .012)], [.007]*2, ROPE[1], 3), tube([g(.39, 3.84, .012), g(.42, 3.74, .012)], [.007]*2, ROPE[1], 3)]+[place(lathe([(r, 0), (r*.8, .008), (0, .010)], color="fbf9ff", sides=7, bevel=0), (x, y, dish(math.hypot(x, y))+.002)) for x, y, r in [(q*math.cos(math.radians(t)), q*math.sin(math.radians(t)), s) for q, t, s in ((.30, 20, .035), (.30, 160, .035), (.33, 90, .035), (.42, 55, .035), (.42, 125, .035), (.44, 5, .03), (.44, 175, .03), (.43, 255, .03), (.44, 305, .03))]]
    skin = pivot(join(K, "Skin"), (0, 0, .82)); parent(skin, base); tail = join([worm([(0, -.80, .74), (.05, -.90, .50), (.16, -.86, .22), (.32, -.78, .06), (.44, -.68, .05)], [.05, .035, .022, .013, .004], hide("8f88b8", "e6e2f4"), 6, 10)], "RayTail"); parent(tail, base)
    # the cloud
    c0 = V((0, -.20, 1.86)); puff = lambda q, n: mix(mix("4f6689", "8ea6c6", max(0, min(1, 1+n.z))), "f4f8fc", max(0, min(1, .30+.75*n.z))); cl = pivot(join([ball(r, c0+V(p), puff, (1, 1, .82), 2) for r, p in ((.27, (0, 0, .05)), (.21, (-.29, .02, -.03)), (.22, (.29, -.02, -.02)), (.18, (.10, .17, -.06)), (.17, (-.14, -.16, -.05)))], "Cloud"), c0); parent(cl, base)
    # the drummer on the back of the rim
    O, W = mer("Player", (0, -.60, .80), 0, base, .92, tail=(TEAL, CORALL), coat=SEAL, hair="7a3b2a", hands=((-.17, .24, .40), (.17, .24, .40)), curl=1); 
    for s, n_ in ((-1, "MalletL"), (1, "MalletR")): h = W((s*.17, .24, .40)); d = V((-s*.10, .30, -.16)); ml = pivot(join([tube([h-d*.25, h+d], [.014, .014], lit(DRIFTL), 5), ball(.055, h+d, CORAL, detail=2)], n_), h); parent(ml, O["L" if s < 0 else "R"])
    pp = PEG[5]; pn, kp = pennant(pp+V((.02, -.02, .62)), .32, .13, 3, base, T=4.0, c=SEA, trim="f0f4f6", ang=-20); pole = join([tube([pp+UP*.2, pp+V((.02, -.02, .72))], [.018, .013], lit(DRIFTL), 5)], "Pole"); parent(pole, base); empty("Muzzle", (0, 0, .94), base)
    L = [tube([V((.80*math.cos(a), .80*math.sin(a), .50-.07*abs(math.sin(3*a)))) for a in (2*math.pi*i/36 for i in range(37))], [.014]*37, ROPE[0], 4)]
    for i in range(12):
        a = math.radians(30*i+15); p = V((.815*math.cos(a), .815*math.sin(a), .43)); L += [ball(.052, p, CORAL if i % 4 == 1 else CREAM, detail=1)] if i % 2 else [limpet(p, .06, CREAM, V((math.cos(a), math.sin(a), 0)))]
    l2 = join(L, "Lv2"); parent(l2, base); L = []
    for s in (-1, 1): p = V((s*.62, .46, .50)); L += [lathe([(.10, 0), (.16, .10), (.18, .24)], p, lambda q, n: mul("d9a94e", 1.15 if n.z > .3 else .9), 12, bevel=0, kind="metal"), lathe([(.185, 0), (.185, .03), (0, .035)], p+UP*.24, SKL, 12, bevel=0), torus(.185, .017, p+UP*.24, "gold", (0, 0, 0), 12, 4)]
    L += [hoop(.80, .795, .05, 24, 0, "gold", .02)]; l3 = join(L, "Lv3"); parent(l3, base)
    T = 2.6; TI = 4.0; drum_ = lambda s: soft([(0, (0, 0, 0)), (.10, (34, 0, 0)), (.30, (-16, 0, 0)), (.42, (0, 0, 0)), (.62, (0, 0, 0)), (.84, (74, 0, 0)), (.90, (-22, 0, 0)), (1.05, (10, 0, 0)), (1.4, (0, 0, 0)), (1.6, (-10, 0, 0)), (1.75, (0, 0, 0)), (1.95, (-10, 0, 0)), (2.2, (0, 0, 0)), (T, (0, 0, 0))] if s < 0 else [(0, (0, 0, 0)), (.32, (0, 0, 0)), (.42, (34, 0, 0)), (.60, (-16, 0, 0)), (.68, (6, 0, 0)), (.84, (74, 0, 0)), (.90, (-22, 0, 0)), (1.05, (10, 0, 0)), (1.45, (0, 0, 0)), (1.78, (-10, 0, 0)), (1.95, (0, 0, 0)), (T, (0, 0, 0))], T, 1)
    dip = [(0, 1), (.28, 1), (.31, (1, 1, .4)), (.38, 1), (.58, 1), (.61, (1, 1, .4)), (.68, 1), (.88, 1), (.91, (1, 1, -1.2)), (1.0, (1, 1, 2.0)), (1.1, (1, 1, .2)), (1.2, (1, 1, 1.5)), (1.3, (1, 1, .7)), (1.42, 1), (T, 1)]
    fire = {O["L"]: {"rot": drum_(-1)}, O["R"]: {"rot": drum_(1)}, skin: {"scale": dip}, base: {"loc": soft([(0, (0, 0, 0)), (.62, (0, 0, 0)), (.85, (0, 0, -.03)), (.95, (0, 0, .05)), (1.1, (0, 0, 0)), (T, (0, 0, 0))], T)}, cl: {"scale": soft([(0, 1), (.60, 1.10), (.86, 1.02), (.95, 1.25), (1.3, 1.14), (2.2, 1.10), (T, 1)], T)}, O["Body"]: {"loc": soft([(0, (0, 0, 0)), (.62, (0, 0, 0)), (.84, (0, 0, .07)), (.93, (0, 0, 0)), (T, (0, 0, 0))], T)}, O["Skull"]: {"rot": soft([(0, (0, 0, 0)), (.85, (10, 0, 0)), (.95, (-6, 0, 0)), (1.4, (16, 0, 8)), (2.2, (16, 0, -8)), (T, (0, 0, 0))], T)}, **{o: {"rot": [(T*k/8, v) for k, (_, v) in enumerate(kp[o]["rot"])]} for o in kp}}
    idle = {cl: {"loc": soft([(0, (0, 0, 0)), (1, (.03, 0, .04)), (2, (0, 0, 0)), (3, (-.03, 0, .04)), (4, (0, 0, 0))], TI, 4)}, O["Body"]: {"rot": soft([(0, (0, 0, 0)), (1, (0, 5, 0)), (2, (0, 0, 0)), (3, (0, -5, 0)), (4, (0, 0, 0))], TI, 4)}, O["R"]: {"rot": soft([(0, (0, 0, 0)), (.9, (0, 0, 0)), (1.05, (-9, 0, 0)), (1.2, (0, 0, 0)), (3, (0, 0, 0)), (3.15, (-9, 0, 0)), (3.3, (0, 0, 0)), (4, (0, 0, 0))], TI)}, **kp}
    built(S, idle, fire, T, TI)
def rain_drum_trim(T):
    m = {}; puff = lambda lo, hi: (lambda q, n: mix(lo, hi, max(0, min(1, .5+.62*n.z)))); c0 = T["Cloud"].matrix_world.translation
    m["A1_Cloud"] = [ball(r, c0+V((.42, .30, -.16))+V(p), puff("8a9fbd", "f4f8fc"), (1, 1, .82), 2) for r, p in ((.17, (0, 0, .03)), (.12, (-.17, .03, -.02)), (.13, (.17, 0, -.01)))]
    b = V((-.66, .40, 0)); m["B1"] = [lathe([(.11, .02), (.145, .16), (.145, .26), (.12, .40)], b, lambda q, n: mul(DRIFTL, .85+.3*abs(math.sin(math.atan2(q.y-b.y, q.x-b.x)*5))), 10, bevel=0), hoop(.142, .12, .03, 10, 0, "iron", .012), lathe([(.112, 0), (0, .01)], b+UP*.40, WATERL, 10, bevel=0)]; place(m["B1"][1], b); m["B1"].append(tube([b+V((.02, 0, .38)), b+V((-.03, .06, .60))], [.014, .012], lit(DRIFTL), 5))
    m["A2"] = []
    for i in range(14):
        a = 2*math.pi*(i+.5)/14; d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); mb = MB(); l = .28+.16*((i*5) % 3)/2; P = [d*(.845+.012*math.sin(k*2+i))+UP*(.80-l*k/3)+s*.02*math.sin(k*1.7+i) for k in range(4)]
        for k in range(3): w0, w1 = .058*(1-k/3.4), .058*(1-(k+1)/3.4); [mb.face((P[k]-s*w0+d*o, P[k]+s*w0+d*o, P[k+1]+s*w1+d*o, P[k+1]-s*w1+d*o), [KELPL, KELP, KELP, KELPL], d*o) for o in (.004, -.004)]
        m["A2"].append(mb.obj())
    m["B2"] = [hewn(.17, .15, .15, (.66, .26, .03), "ffffff", (0, 0, 20), seed=2), hewn(.13, .12, .12, (.72, .06, .03), "ffffff", (0, 0, 50), seed=3)]+[crystal(.03, .10, (.80*math.cos(a), .80*math.sin(a), .10), (math.cos(a)*.6, math.sin(a)*.6, 1), 5, seed=i, lo="cfe0e8", hi="ffffff") for i, a in enumerate(math.radians(x) for x in (15, 40, 75, 100, 200, 220, 330))]
    m["A3"] = [aim(cone(.030, l, (0, 0, 0), lambda q, n: mix("ice", "snow", .3+.5*n.z), 5, bevel=0), V((.835*math.cos(a), .835*math.sin(a), .80)), (math.cos(a)*.08, math.sin(a)*.08, -1)) for a, l in ((2*math.pi*(i+.25)/20, .14+.12*((i*7) % 4)/3) for i in range(20))]
    z = [(-.05, .16), (.06, .16), (.02, .03), (.09, .03), (-.05, -.20), (-.01, -.03), (-.08, -.03)]; m["B3_Cloud"] = put([cprism(z, .05, color="ffd24a", kind="glow_window")], c0+V((.0, -.34, -.16)), (0, 0, 0), 1.6); return m
# ================================================================ 4 the Eel Run
RUN = [(-2.62, -.62, 0), (-2.0, -.46, 0), (-1.38, .10, 0), (-.75, .40, 0), (0, 0, 0), (.75, -.40, 0), (1.38, -.10, 0), (2.0, .46, 0), (2.62, .62, 0)]
def way(u): L = line(RUN, 60); x = u*60; i = min(int(x), 59); return L[i].lerp(L[i+1], x-i)
def half(u): return .37+.17*max(0, 1-min(u, 1-u)/.16)**.5          # half the breadth of the water: it swells to a round basin at both ends
def eel_run():
    S = "eel_run"; f = far(S); N = 44; mb = MB(); wa = MB(); R = random.Random(4); ends = [None, None]
    def cut(u): p = way(u); q = way(min(1, u+.01))-way(max(0, u-.01)); q.normalize(); return p, V((-q.y, q.x, 0)), q
    L = [cut(i/N) for i in range(N+1)]; w = [half(i/N) for i in range(N+1)]
    def ring_(side_):          # the shore of the water, all round, both ends closed in a half circle
        P = [L[i][0]+L[i][1]*w[i]*k for k, rng_ in ((1, range(N+1)), (-1, range(N, -1, -1))) for i in rng_]; e = L[N]; b = [e[0]+(e[1]*math.cos(a)+e[2]*math.sin(a))*w[N] for a in (math.radians(x) for x in (30, 60, 90, 120, 150))]; s = L[0]; c = [s[0]+(-s[1]*math.cos(a)-s[2]*math.sin(a))*w[0] for a in (math.radians(x) for x in (30, 60, 90, 120, 150))]; return P[:N+1]+b+P[N+1:]+c
    shore = ring_(0); n = len(shore); mid = [sum((shore[(i+k) % n] for k in (-1, 0, 1)), V())/3 for i in range(n)]
    out = []
    for i in range(n): a = shore[(i-1) % n]; b = shore[(i+1) % n]; d = (b-a).normalized(); out.append(V((d.y, -d.x, 0)))
    if (shore[2]+out[2]*.1-L[2][0]).length < w[2]: out = [-o for o in out]
    H = lambda i: .43+.05*noise.noise(shore[i]*1.4); Z = -.0; rows = []
    for i in range(n):
        p, o = shore[i], out[i]; room = max(.16, min(.62, next((x/50 for x in range(8, 40) if f(p+o*x/50) < .14), .7))); h = H(i); rows.append([p-o*.02+UP*.20, p+o*.02+UP*(h-.03), p+o*.10+UP*h, p+o*(.12+room*.32)+UP*(h-.03), p+o*(.10+room*.70)+UP*h*.55, p+o*(.10+room)+UP*(-.04)])
    for i in range(n):
        j = (i+1) % n; c = tone(STONE, .10); K = [mul(TEALD, 1.0), mul(c, .85), mix(c, STONEL, .75), mix(c, STONEL, .35), mul(c, .85), mul(mix(c, KELP, .35), .7)]
        for k in range(5): mb.face((rows[i][k], rows[j][k], rows[j][k+1], rows[i][k+1]), [K[k], K[k], K[k+1], K[k+1]], (out[i]*(-1 if k == 0 else 1))+UP*(.2 if k == 0 else 1.2))
    Fo = [bed(S, .05, near_line(RUN, .78, .98), c=("6f8a4c", SANDW, SAND), rough=.03, edge=.2)]
    B = [mb.obj()]; z0 = .33; mw = [p.copy() for p in shore]
    for i in range(N):
        a, b = L[i], L[i+1]
        for k0, k1 in ((-1, -.6), (-.6, 0), (0, .6), (.6, 1)): q = [a[0]+a[1]*w[i]*k0+UP*z0, b[0]+b[1]*w[i+1]*k0+UP*z0, b[0]+b[1]*w[i+1]*k1+UP*z0, a[0]+a[1]*w[i]*k1+UP*z0]; c = {1: WATERL, .6: WATER, 0: mul(WATER, .72)}; wa.face(q, [c[abs(k0)], c[abs(k0)], c[abs(k1)], c[abs(k1)]], UP)
    for e, s in ((L[N], 1), (L[0], -1)):
        A = [math.radians(-90+30*x) for x in range(7)]; P = [e[0]+(e[1]*math.sin(a)+e[2]*s*math.cos(a))*(w[0])+UP*z0 for a in A]
        for p, q in zip(P, P[1:]): wa.face((e[0]+UP*z0, p, q), [mul(WATER, .72), WATERL, WATERL], UP)
    B.append(wa.obj())
    # boulders that lean on the banks and fill the corners
    for i in range(3, n, 6):
        p, o = shore[i], out[i]; room = f(p+o*.10); r = min(.24, .10+room*.24)
        if room > .30: q = p+o*(.16+r*1.2); B.append(ball(r, (q.x, q.y, r*.45), lambda x, m: mix(mul(STONED, 1.05), STONEL, max(0, m.z)), (1.15, 1, .85), 2, .28, i))
    for u, s in ((.30, -1), (.70, 1)): p, o, _ = cut(u); B.append(kelp(p+o*s*.66+UP*.06, .42, 5, int(u*10), "5d8a4c"))
    B += [limpet(shore[i]+out[i]*.10+UP*(H(i)-.01), .065, CREAM) for i in (9, 30, 62)]+[starfish(shore[72]+out[72]*.14+UP*(H(72)-.005), .11, CORAL, 15)]
    # brass hoops over the channel, a coil with a bright bead on each: here it gathers its lightning; no higher than its flag was, for flyers rise over a tower by its height
    for i, u in enumerate((.17, .39, .61, .83)):
        p, o, q = cut(u); r = half(u)+.17; z = .79 if i in (1, 2) else .73; A = [p+o*(r*math.cos(math.pi*k/10))+UP*(.40+(z-.40)*math.sin(math.pi*k/10)**.8) for k in range(11)]; B.append(tube(A, [.050, .046, .042, .040, .040, .040, .040, .040, .042, .046, .050], lit("e8a93c"), 7))
        B += [aim(lathe([(.10, -.02), (.10, .05), (0, .05)], color=lit("c47f35"), sides=8, bevel=0), A[k], UP) for k in (0, 10)]+[place(torus(.075-.010*j, .020, color="d98e52", seg=9, sides=4, kind="vc"), p+UP*(z+.03+.042*j)) for j in range(4)]+[ball(.085, p+UP*(z+.245), "8ff5e0", detail=2, kind="glow_mana")]
    foot = join(Fo, "Foot"); base = join(B, "Base")
    # the eel: nine pieces that follow one another down the channel
    M = 9; LEN = 2.3; D, DL, BE = "274a8a", "4a7bc4", "f3e3b4"; rr = lambda u: float(smooth([(0, .085), (.06, .135), (.16, .125), (.6, .115), (.88, .06), (1, .015)], u)[0]); seg = LEN/M; eel = []
    skin_ = hide(D, BE)
    for i in range(M):
        U0, U1 = i/M, min(1, (i+1.35)/M); o = worm([(0, -(x)*(U1-U0)*LEN, 0) for x in (0, .33, .66, 1)], [rr(U0+(U1-U0)*x) for x in (0, .33, .66, 1)], lambda u, a: skin_(u, a), 9, 0, 1.0); L_ = [o]
        if i > 0: f_ = MB(); h = .09 if i < M-1 else .06; [f_.face(((s*.004, .0, rr(U0)*.8), (s*.004, -seg*.5, rr(U0)*.85+h), (s*.004, -seg*1.15, rr(min(1, U0+.12))*.8)), [TEALL, "8fe6d2", TEALL], (s, 0, 0)) for s in (1, -1)]; L_.append(f_.obj())
        if 0 < i < M-1: L_ += [ball(.026, (s*rr(U0)*.93, -seg*.45, .035), "8ff5e0", detail=1, kind="glow_mana") for s in (1, -1)]
        if i == 0: L_ += [ball(.135, (0, .02, .0), lambda q, n: skin_(0, n.z), (.92, 1.35, .86), 2)]+[ball(.040, (s*.082, .095, .070), "fff3c0", detail=1) for s in (1, -1)]+[ball(.021, (s*.092, .128, .080), "1a2030", detail=1) for s in (1, -1)]+[cbox((.075, .022, .020), (s*.080, .118, .108), D, (0, s*22, 0), ch=0) for s in (1, -1)]
        o = join(L_, "Eel" if i == 0 else "Eel%d" % (i+1)); eel.append(o)
        if i == 0: jaw = pivot(join([worm([(0, .0, -.045), (0, .10, -.05), (0, .19, -.03)], [.085, .080, .035], lambda u, a: col(BE) if a < .5 else mul(CORALD, .9), 8, 6, flat=.5)], "Jaw"), (0, 0, -.045)); parent(jaw, o)
    deep = .30; T, TI = 1.3, 6.0
    TOTAL = sum((a-b).length for a, b in zip(line(RUN, 60), line(RUN, 60)[1:]))
    def lane(s):
        """Where one is after s units of its round: down on one side, about in the basin, back on the other."""
        s = s % (2*TOTAL); dn = s < TOTAL; u = s/TOTAL if dn else 2-s/TOTAL; u = .035+.93*u; p, o, q = cut(u); k = .13*math.sin(math.pi*min(1, min(u, 1-u)*7)) if True else 0; return p+o*(k if dn else -k)*1.0+UP*deep
    def poses(head_s, lift=lambda i: 0.0):
        P = [lane(head_s-i*seg)+UP*lift(i) for i in range(M+1)]; out = []
        for i in range(M): d = (P[i]-P[i+1]); d = d if d.length > .02 else V((0, 1, 0)); out.append((P[i], (math.degrees(math.asin(max(-1, min(1, d.normalized().z)))), 0, math.degrees(math.atan2(-d.x, d.y)))))
        return out
    s0 = TOTAL*.60; rest = poses(s0, lambda i: 0)
    for o, (p, r) in zip(eel, rest): o.location = p; parent(o, base)
    def keys(length, S_, lift, dt=1/15):
        K = {o: {"loc": [], "rot": []} for o in eel}; n = round(length/dt); last = [None]*M
        for f_ in range(n+1):
            t = f_*dt
            for i, (p, r) in enumerate(poses(S_(t), lambda i: lift(t, i))):
                z = r[2]
                if last[i] is not None:
                    while z-last[i] > 180: z -= 360
                    while z-last[i] < -180: z += 360
                last[i] = z; K[eel[i]]["loc"].append((t, tuple(p-rest[i][0]))); K[eel[i]]["rot"].append((t, (r[0], r[1], z)))
        return K
    idle = keys(TI, lambda t: s0+2*TOTAL*t/TI, lambda t, i: .055*math.sin(2*math.pi*(t*1.2-i*.16)))
    up = lambda t: float(smooth([(0, 0), (.10, .10), (.28, 1), (.36, .95), (.60, 0), (T, 0)], t)[0])
    fire = keys(T, lambda t: s0+.35*float(smooth([(0, 0), (.3, .2), (.6, .5), (T, 1)], t)[0]), lambda t, i: up(t)*(.95, .66, .36, .10, 0, 0, 0, 0, 0, 0)[i]+(-.02 if .55 < t < .8 else 0), 1/30)
    fire[jaw] = {"rot": soft([(0, (0, 0, 0)), (.18, (-8, 0, 0)), (.29, (-42, 0, 0)), (.45, (-30, 0, 0)), (.6, (0, 0, 0)), (T, (0, 0, 0))], T)}
    pp, po, _ = cut(.02); pt = pp+V((-.02, .74, 0)); pn, kp = pennant(pt+V((0, 0, 1.0)), .44, .15, 3, base, T=3.0, c=TEALL, trim=TEAL, ang=160); pole = join([tube([pt+UP*.05, pt+V((.04, .02, .6)), pt+V((0, 0, 1.12))], [.030, .024, .016], lit(DRIFTL), 5)], "Pole"); parent(pole, base); empty("Muzzle", cut(.52)[0]+UP*1.15, base)
    kp2 = {o: {"rot": kp[o]["rot"]+[(3.0+t, v) for t, v in kp[o]["rot"][1:]]} for o in kp}; idle.update(kp2); fire.update({o: {"rot": [(T*k/8, v) for k, (_, v) in enumerate(kp[o]["rot"])]} for o in kp})
    X = []
    for i in range(6, n, 11): X += coral(shore[i]+out[i]*.13+UP*(H(i)-.05), .24, (CORAL, CORALL)[i % 2], i, 3, tuple(out[i]*.4))
    X += [limpet(shore[i]+out[i]*.05+UP*(H(i)-.02), .055, CREAMD) for i in range(3, n, 9)]; l2 = join(X, "Lv2"); parent(l2, base)
    X = [tube([p+o*.07+UP*(H(i)+.012) for i, (p, o) in enumerate(zip(shore, out))]+[shore[0]+out[0]*.07+UP*(H(0)+.012)], [.030]*(n+1), "gold", 5, "metal")]+[x for e, s in ((L[N], 1), (L[0], -1)) for x in put(scallop(.42, (CREAM, "gold"), 7, .13), e[0]+e[2]*s*(w[0]+.10)+UP*.30, (-8, 0, math.degrees(math.atan2(-e[2].x*s, e[2].y*s))+180))]+[pearl(.085, e[0]+e[2]*s*(w[0]+.02)+UP*.47) for e, s in ((L[N], 1), (L[0], -1))]
    l3 = join(X, "Lv3"); parent(l3, base); built(S, idle, fire, T, TI)
def eel_run_trim(T):
    m = {}; cut = lambda u: (way(u), (lambda q: V((-q.y, q.x, 0)))((way(min(1, u+.01))-way(max(0, u-.01))).normalized())); e = T["Eel"].matrix_world
    ring_ = [torus(.150, .040, (0, -.13, 0), CORAL, (90, 0, 0), 12, 6, "vc")]+[aim(cone(.028, .10, (0, 0, 0), CORALL, 5, bevel=0), (.165*math.cos(a), -.13, .165*math.sin(a)), (math.cos(a), 0, math.sin(a))) for a in (2*math.pi*i/8 for i in range(8))]
    for o in ring_: o.data.transform(Matrix.Translation(e.translation) @ e.to_3x3().normalized().to_4x4())
    m["A1_Eel"] = ring_; m["B1"] = []
    for u, s in ((.22, 1), (.50, -1), (.80, 1)): p, o = cut(u); q = p+o*s*(half(u)+.13)+UP*.40; m["B1"] += [lathe([(.10, 0), (.115, .05), (.085, .12), (.092, .15), (.062, .23), (.068, .26), (.040, .34), (.044, .37), (0, .52)], q, lambda x, n: mix("f3e2ff", "b06ad8", .5+.5*math.sin(x.z*34)), 8, bevel=0), ball(.040, q+UP*.53, "a8fff0", detail=1, kind="glow_mana")]
    p, o = cut(.5); k = p+V((.12, .55, 1.95)); b = MB(); F = [(0, .30), (.17, .06), (.06, -.18), (.14, -.34), (0, -.27), (-.14, -.34), (-.06, -.18), (-.17, .06)]
    for i in range(8):
        a, c = F[i], F[(i+1) % 8]
        for s in (1, -1): b.face((k+V((0, .02*s, .02)), k+V((a[0], 0, a[1]))+V((0, .006*s, 0)), k+V((c[0], 0, c[1]))+V((0, .006*s, 0))), [CORALL, CORAL if i % 2 else "ffd98a", CORAL if i % 2 else "ffd98a"], (0, s, 0))
    m["A2"] = put([b.obj()], (0, 0, 0))+[ball(.03, k+V((0, .022, .15)), "ffffff", detail=1), tube([k+UP*-.27, k+V((.02, -.05, -.8)), p+o*.55+UP*.44], [.007]*3, "eef4f8", 4), ball(.055, p+o*.55+UP*.45, STONE, detail=1)]
    m["B2"] = []
    for u, s in ((.38, 1), (.62, -1)): p, o = cut(u); q = p+o*s*.62+UP*.18; m["B2"] += [tube([q, q+UP*.42], [.040, .034], lit(DRIFTL), 6), ball(.105, q+UP*.52, "e08a52", detail=2, kind="metal"), torus(.108, .013, q+UP*.52, "ffd98a", (0, 0, 0), 12, 4)]+[tube([q+UP*.52+V((.10*math.cos(a), .10*math.sin(a), .02)), q+UP*.60+V((.17*math.cos(a+.3), .17*math.sin(a+.3), 0)), q+UP*.56+V((.24*math.cos(a), .24*math.sin(a), .06))], [.010, .009, .002], "fff", 4, "glow_mana") if False else tube([q+UP*.55+V((.09*math.cos(a), .09*math.sin(a), .02)), q+UP*.63+V((.16*math.cos(a+.4), .16*math.sin(a+.4), 0)), q+UP*.60+V((.23*math.cos(a), .23*math.sin(a), .05))], [.012, .010, .002], "ffffff", 4, "glow_mana") for a in (.5, 2.6, 4.6)]
    # A3: a small golden eel in the left basin, curled up
    c = way(.035); P = [c+V((.24*math.cos(a), .24*math.sin(a), .33+.02*math.sin(3*a))) for a in (math.radians(20*i) for i in range(13))]; m["A3"] = [worm(P, [.060, .085, .080, .078, .072, .065, .05, .035, .010], hide("e0a92e", "fff2c0"), 8, 20), ball(.092, P[0]+V((0, -.05, .03)), lambda q, n: mix("fff2c0", "e8b53c", max(0, min(1, .6+n.z))), (.9, 1.3, .85), 2)]+[ball(.024, P[0]+V((s*.055, -.11, .075)), "1a2030", detail=1) for s in (1, -1)]
    m["B3"] = []
    for i, (u, s) in enumerate(((.15, -1), (.29, 1), (.44, 1), (.57, -1), (.71, -1), (.86, 1))):
        p, o = cut(u); q = p+o*s*(half(u)+.13)+UP*.46; m["B3"] += [ball(.075, q, "3f5fd0", (1, 1, .8), 1)]+[aim(cone(.014, .13, (0, 0, 0), "9fc0ff", 3, bevel=0), q+d*.05, d) for d in [V((math.cos(a)*math.cos(t), math.sin(a)*math.cos(t), math.sin(t))) for t, k in ((.15, 7), (.75, 5), (1.5, 1)) for a in (2*math.pi*(j+t)/k for j in range(k))]]
    return m
TRIMS = dict(conch_horn=conch_horn_trim, harpoon_skiff=harpoon_skiff_trim, rain_drum=rain_drum_trim, eel_run=eel_run_trim)
if __name__ == "__main__": run(globals(), ["conch_horn", "harpoon_skiff", "proj_harpoon", "rain_drum", "eel_run"])
