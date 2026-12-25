"""Three towers of the Ravenfolk: Gargoyle Ledge, Black Ferry, Locked Mausoleum.
    python art/build.py sw5.py --only=gargoyle_ledge,black_ferry,locked_mausoleum,proj       the towers and what flies (proj_gargoyle)
    python art/build.py trim_a.py --only=gargoyle_ledge --check                              the six upgrade parts (ledge_trim, ferry_trim, tomb_trim below)
    python art/build.py look.py --out=x "--put=gargoyle_ledge@0,0+3^aba" --anim=fire --times=0,.3,.4,1.3
None of them turns (no Head). Their colours: slate with light edges, violet cloth, tarnished silver, pale lantern light."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big
import shapes, engines_parts as EP
from spear import rail
SLATE, SLATEL, SLATED, SILVER, VIOLET, PLUM, INK = "6f778e", "b4bbcb", "3d4358", "bcc3d2", "7650ab", "4b3a68", "2b2d3d"
TILES = ("4a5270", "535b7a", "414863", "5c5a80"); OAK, OAKD, OAKL = "6f503c", "4d382c", "9b7450"
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
def put(L, at=(0, 0, 0), rot=(0, 0, 0), k=1.0): return [place(o, at, rot, k) for o in L if o]
lit = lambda c, a=1.25, b=.82: (lambda p, n: mul(c, a if n.z > .3 else 1.0 if n.z > -.2 else b))
METAL = lambda c=SILVER: (lambda p, n: mul(c, 1.15 if n.z > .3 else .9 if n.z > -.3 else .6))
def part(L, name, at=(0, 0, 0), par=None): o = join([x for x in L if x], name); pivot(o, at); return parent(o, par) if par else o
count_ = lambda o: (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(count_(c) for c in o.children)
def dusk(o):
    """The paving of the Ravenfolk: the same stones in slate; what is blue and gold in the kerb becomes violet and silver."""
    for l in o.data.color_attributes["Col"].data:
        r, g, b, _ = l.color
        if b > 1.8*r and b > g*1.3: q = mul(VIOLET, .75+b)
        elif r > 2.2*b and r > g*1.15 and r > .3: q = mul(SILVER, 1.1)
        elif g > 1.25*r and g > 1.6*b: q = (r*.62, g*.66, b*.9)
        else: q = (r*.47, g*.51, b*.66)
        l.color = (*[min(1, x) for x in q[:3]], 1)
    return o
def sweep(f, T, n=24): return [(T*i/n, f(T*i/n)) for i in range(n+1)]
def ease(a, b, t): x = max(0, min(1, (t-a)/(b-a))); return x*x*(3-2*x)
def flag(w, h, c=VIOLET, trim=SILVER, tail=.10, n=4):
    """A hanging cloth with a swallow's tail, facing +Y, its top at the origin, a silver feather on it: about 50 triangles."""
    mb = MB(); X = [w*(i/n-.5) for i in range(n+1)]; Z = [0, .5, 1]; q = lambda i, z: V((X[i]*(1+.06*z), .022+(.018 if i % 2 else -.010)*(1+z), -z*(h+tail*abs(2*i/n-1))))
    for a, b in zip(Z, Z[1:]):
        for i in range(n): mb.face((q(i, a), q(i+1, a), q(i+1, b), q(i, b)), [mul(c, (1.15 if i % 2 else .85)*(1.1-.25*z)) for z in (a, a, b, b)], (0, 1, 0))
    for i in range(n): e = V((0, .006, 0)); mb.face((q(i, 1)+e, q(i+1, 1)+e, q(i+1, .88)+e, q(i, .88)+e), mul(trim, 1.0 if i % 2 else .82), (0, 1, 0))
    m = lambda x, z: V((x*w, .058, -z*h)); mb.face((m(-.02, .72), m(.14, .52), m(.12, .28), m(0, .14)), mul(trim, 1.1), (0, 1, 0)); mb.face((m(-.02, .72), m(0, .14), m(-.10, .30), m(-.13, .52)), mul(trim, .85), (0, 1, 0)); return spare(mb.obj())
def chain(a, b, sag=0.0, l=.26, w=.17, t=.036, c=SILVER, up=UP):
    """A chain of thick links from a to b: one lies flat, the next stands on edge. About 20 triangles a link."""
    a, b = V(a), V(b); n = max(2, round((b-a).length/(l*.74))); P = [a.lerp(b, i/n)-UP*sag*4*(i/n)*(1-i/n) for i in range(n+1)]; mb = MB()
    for i in range(n):
        m = (P[i]+P[i+1])/2; x = (P[i+1]-P[i]).normalized(); y = V(up).cross(x).normalized(); z = x.cross(y); L = ((P[i+1]-P[i]).length*1.34)/2
        if i % 2 == 0:
            O = [(-L, 0), (-L*.55, -w/2), (L*.55, -w/2), (L, 0), (L*.55, w/2), (-L*.55, w/2)]; q = lambda p, k, h: m+x*(p[0]*(1-k*2*t/L*.8))+y*(p[1]*(1-k*2*t/w*1.0))+z*h
            for j in range(6):
                p, r = O[j], O[(j+1) % 6]; o = y*(p[1]+r[1])+x*(p[0]+r[0]); mb.face((q(p, .5, t*.8), q(r, .5, t*.8), q(r, 0, 0), q(p, 0, 0)), mul(c, 1.15 if o.y < 0 or o.z > 0 else .95), o+z*.1); mb.face((q(p, .5, t*.8), q(r, .5, t*.8), q(r, 1, 0), q(p, 1, 0)), mul(c, .7), z-o*.2)
        else:
            for s in (-1, 1): u = y*s*t*.7; mb.face((m-x*L-z*.03+u*0, m-x*L*.7+z*w*.42+u, m+x*L*.7+z*w*.42+u, m+x*L-z*.03), mul(c, 1.0 if s < 0 else .8), y*s+z*.6)
            mb.face((m-x*L*.7+z*w*.42-y*t*.7, m-x*L*.7+z*w*.42+y*t*.7, m+x*L*.7+z*w*.42+y*t*.7, m+x*L*.7+z*w*.42-y*t*.7), mul(c, 1.25), z)
    return mb.obj("metal", "chain")
def padlock(k=.3, c=SILVER, band=None, open_=False):
    """A fat padlock facing +Y, its bow at the top, the middle of its body at the origin, k wide."""
    O = [(-.5, -.30), (-.36, -.46), (.36, -.46), (.5, -.30), (.5, .28), (.38, .40), (-.38, .40), (-.5, .28)] if k > .24 else [(-.42, -.46), (.42, -.46), (.5, .40), (-.5, .40)]; b = [cprism([(x*k, z*k) for x, z in O], k*.42, color=METAL(c), ch=k*.05 if k > .35 else 0, kind="metal")]
    b.append(tube([V((x*k, 0, z*k+(.12*k if open_ else 0))) for x, z in ((-.29, .36), (-.29, .62), (-.15, .82), (.15, .82), (.29, .62), (.29, .36 if not open_ else .5))], [k*.09]*6, METAL(mix(c, "iron", .45)), 5 if k > .35 else 3, "metal")); mb = MB(); y = k*.235
    A = [V((math.cos(a)*k*.13, y, math.sin(a)*k*.13+k*.05)) for a in (2*math.pi*i/6 for i in range(6))]; mb.face(A, INK, (0, 1, 0)); mb.face([V((x*k, y, z*k)) for x, z in ((-.05, 0), (.05, 0), (.09, -.26), (-.09, -.26))], INK, (0, 1, 0)); b.append(mb.obj())
    if band: b.append(cprism([(x*k*1.03, z*k) for x, z in ((-.5, .16), (.5, .16), (.5, .29), (-.5, .29))], k*.47, color=METAL(band), kind="metal"))
    return b
# ================================================================ Gargoyle Ledge
GP = [V((*c, 0)) for c in shapes.centres("gargoyle_ledge")]; ZE, ZR, ZP, GW = 1.30, 1.84, 1.98, .56          # the eave, the ridge, where the gargoyles sit; half the width of the roof
GK = 1.42; YAW = dict(Leaper=0, G1=168, G3=-62, Eager=50); SEAT = dict(Leaper=GP[2], G1=GP[1], G3=GP[3], Eager=GP[0])
def gstone(c="98a0b4"): return lambda p, n: mix(mul(c, 1.28), "f2ead8", .16) if n.z > .5 else mul(c, 1.05) if n.z > .0 else mul(c, .80) if n.z > -.5 else mul(c, .55)
def horned(tris=150):
    """The head of a gargoyle, its neck at the origin, facing +Y: a blunt snout, heavy brows, big ears, two horns that curl back, pale eyes."""
    b = [fuse([ball(.150, (0, .03, .10), squash=(1.05, 1, .92)), ball(.098, (0, .165, .045), squash=(1.12, 1.1, .78)), ball(.075, (0, .145, -.025), squash=(1.25, 1, .7)), tube([(-.135, .115, .150), (0, .185, .115), (.135, .115, .150)], [.038, .050, .038]), ball(.035, (0, .265, .075))], .024, gstone(), tris, 2)]; mb = MB()
    for s in (-1, 1):
        b += [tube([(s*.075, .00, .20), (s*.150, -.05, .31), (s*.165, -.15, .39), (s*.115, -.24, .41)], [.046, .040, .027, 0], lambda p, n: mul("d9d2c4", 1.05 if n.z > 0 else .75), 4), ball(.030, (s*.066, .175, .098), detail=1, kind="glow_frost")]; e = [V((s*.12, .03, .12)), V((s*.31, -.02, .22)), V((s*.13, -.03, .02))]
        for f in (1, -1): mb.face([q+V((0, .008*f, 0)) for q in e], mul("98a0b4", 1.1 if f > 0 else .85), (0, f, .3))
        for x in (.045,): mb.face((V((s*x-.018, .245, .035)), V((s*x+.018, .245, .035)), V((s*x, .255, -.03))), "f3ead6", (0, 1, 0))
    return b+[mb.obj()]
def gbody(bored=False, tris=290):
    """The crouching body, its seat at the origin, facing +Y; bored = he holds his chin on one hand."""
    L = [ball(.19, (0, -.05, .30), squash=(1, .88, 1.25)), ball(.172, (0, .05, .43), squash=(1.08, .9, .95)), tube([(0, .04, .46), (0, .13, .58)], [.12, .09])]
    for s in (-1, 1):
        A = [(s*.17, .05, .47), (s*.215, .17, .27), (s*.13, .25, .06)] if not (bored and s > 0) else [(s*.17, .05, .46), (s*.21, .23, .26), (s*.075, .27, .50)]
        L += [ball(.165, (s*.165, -.03, .155), squash=(.82, 1.15, 1)), ball(.092, (s*.185, .05, .475)), tube(A, [.072, .058, .054]), ball(.072, A[2], squash=(1.1, 1.25, .72)), ball(.080, (s*.215, .155, .05), squash=(1, 1.55, .66))]
    b = [fuse(L, .034, gstone(), tris, 2)]; b.append(tube([(0, -.20, .12), (.10, -.33, .08), (.24, -.35, .04), (.33, -.27, -.03), (.35, -.25, -.15)], [.054, .044, .036, .028, .014], gstone(), 4)); b.append(aim(cone(.055, .13, (0, 0, 0), gstone("7f88a0"), 4, bevel=0), (.35, -.25, -.12), (0, 0, -1))); return b
def gwing(s, spread=0.0, c="66608c"):
    """One wing of skin between stone fingers, its root at the origin (the shoulder blade)."""
    q = lambda x, y, z: V((s*x, y, z)); T = q(.30, -.16, .60); F = [q(.70, -.20, .42), q(.66, -.18, .06), q(.40, -.10, -.20)]; R0 = q(.02, 0, -.12); mb = MB(); O = [T]+F+[R0]; b = []
    for i in range(len(O)-1):
        a, e = O[i], O[i+1]; m = (a+e)/2; m = m.lerp(T, .16 if i else 0) if i < 3 else m.lerp(T, .10)
        for f in (1, -1): d = V((0, .012*f, 0)); mb.face([T+d, a+d, m+d, e+d] if i else [T+d, a+d, q(0, 0, .02)+d][:0] or [T+d, a+d, m+d], mul(c, (1.12, .92, 1.05, .85)[i]*(1 if f < 0 else .8)), (0, f, .1)) if i else None
    for f in (1, -1): d = V((0, .012*f, 0)); mb.face([T+d, R0+d, q(0, 0, .06)+d], mul(c, .8 if f < 0 else .65), (0, f, 0))
    b += [spare(mb.obj()), tube([q(0, 0, 0), q(.17, -.10, .36), T, T+q(.015, .03, .10)], [.060, .048, .036, 0], gstone(), 4)]+[tube([T, f_+(f_-T)*.10], [.030, .008], gstone(), 3) for f_ in F]; return b
BACK = lambda s: V((s*.075, -.155, .47)); NECK = V((0, .13, .57))
def sit(L, n, at=(0, 0, 0), k=1.0): return put(put(L, at), SEAT[n]+UP*ZP, (0, 0, YAW[n]), GK*k)
def world_(p, n, k=1.0): return SEAT[n]+UP*ZP+Matrix.Rotation(math.radians(YAW[n]), 3, "Z") @ (V(p)*GK*k)
def gline(w, ext=.62):
    """The zigzag, moved sideways by w (its south side is +): [(x, y), ...] of its four bends, the ends drawn out by ext."""
    P = [p.copy() for p in GP]; P[0] -= (P[1]-P[0]).normalized()*ext; P[3] += (P[3]-P[2]).normalized()*ext; N_ = [V((b.y-a.y, a.x-b.x, 0)).normalized() for a, b in zip(P, P[1:])]; out = []
    for i, p in enumerate(P): n = N_[0] if i == 0 else N_[2] if i == 3 else (N_[i-1]+N_[i]).normalized()/math.cos(math.radians(30)); out.append(p+n*w)
    return out
def gtiles(seed=3):
    """The crooked roof: rows of slate tiles on both slopes, each with its own shade, a light eave."""
    R = random.Random(seed); mb = MB(); prof = lambda t: ZE+(ZR-ZE)*(max(0, 1-t)**1.2-max(0, t-1)); rows = 4
    for s in (1, -1):
        for r in range(rows):
            t0, t1 = r/rows, (r+1)/rows+.03; A0, A1 = gline(s*GW*t0), gline(s*GW*t1)
            for k in range(3):
                l = (A1[k+1]-A1[k]).length; n = max(3, round(l/.25)); U = [0]+[(i+(.5 if r % 2 else 0))/n for i in range(1, n+(0 if r % 2 == 0 else 0))]+[1]
                for u, v in zip(U, U[1:]):
                    g = .010/l; c = tone(R.choice(TILES), .12, .8, R); dz = .030+R.uniform(0, .014); dr = R.uniform(-.012, .012); q = lambda A, u, z: A[k].lerp(A[k+1], u)+UP*z; o = (A1[k]-A0[k]).normalized() if r or 1 else UP
                    a, b, d, e = q(A0, u+g, prof(t0)+.004), q(A0, v-g, prof(t0)+.004), q(A1, v-g, prof(t1)+dz+dr), q(A1, u+g, prof(t1)+dz-dr); mb.face((a, b, d, e), [mul(c, .88), mul(c, .88), mul(c, 1.22), mul(c, 1.22)], UP); mb.face((e, d, d-UP*.045, e-UP*.045), mul(c, 1.55), (A1[k]-A0[k])*V((1, 1, 0))+UP*.1)
        for t0, t1 in ((0, .4), (.4, 1)):          # what the gaps between the tiles show
            A0, A1 = gline(s*GW*t0), gline(s*GW*t1); [mb.face((A0[k]+UP*(prof(t0)-.012), A0[k+1]+UP*(prof(t0)-.012), A1[k+1]+UP*(prof(t1)-.012), A1[k]+UP*(prof(t1)-.012)), mul(TILES[2], .55), UP) for k in range(3)]
        E0, E1 = gline(s*(GW+.02)), gline(s*(GW-.06))
        for k in range(3): z0, z1 = ZE-.10, ZE+.01; o = E0[k]-E1[k]; mb.face((E0[k]+UP*z0, E0[k+1]+UP*z0, E0[k+1]+UP*z1, E0[k]+UP*z1), mul(SLATEL, .92), o); mb.face((E1[k]+UP*z0, E1[k+1]+UP*z0, E0[k+1]+UP*z0, E0[k]+UP*z0), mul(SLATED, .8), -UP)
    a, b = gline(GW-.05), gline(-GW+.05)
    for k in range(3): mb.face((a[k]+UP*(ZE-.03), a[k+1]+UP*(ZE-.03), b[k+1]+UP*(ZE-.03), b[k]+UP*(ZE-.03)), mul(SLATED, .7), -UP)
    return mb.obj(name="roof")
def ledge():
    foot = dusk(pave("gargoyle_ledge", seed=5)); b = [gtiles()]; idle, fire, both = {}, {}, {}; T, TI = 1.9, 3.2; R = random.Random(4)
    # ---- four square pillars, on each a foot, a head, two brackets; beams of dark oak from one to the next
    for i, p in enumerate(GP):
        a = -30 if i in (0, 3) else 0; b += [cbox((.62, .62, .13), p+UP*(TOP-.02), SLATE, (0, 0, a), 0), cbox((.42, .42, .84), p+UP*(TOP+.10), lambda q, n, i=i: mul(SLATEL if n.z > .2 else SLATE, 1.05 if n.x-n.y*.6 > .3 else .92 if n.y > .3 else 1.12), (0, 0, a), .05, .94), cbox((.58, .58, .13), p+UP*1.03, lambda q, n: mul(SLATEL, 1.0 if n.z > -.2 else .6), (0, 0, a), 0)]
        # the block on which he sits comes up through the roof
        b += [cbox((.60, .60, .42), p+UP*(ZP-.50), lambda q, n: mul(SLATE, 1.15 if n.z > .3 else .95), (0, 0, a), 0), cbox((.72, .72, .10), p+UP*(ZP-.10), lambda q, n: mul(SLATEL, 1.10 if n.z > .3 else .92 if n.z > -.3 else .55), (0, 0, a), .025)]
    L = gline(0, .58)
    for k in range(3): b.append(rail(L[k]+UP*(ZE-.10), L[k+1]+UP*(ZE-.10), .24, .17, OAK, seed=k+3))
    for k in range(3): b.append(rail(L[k]+UP*(ZR+.02), L[k+1]+UP*(ZR+.02), .13, .10, SLATEL, seed=k+9))
    # ---- the two gables: plaster of violet grey between light boards, a round pale window
    G0, G1, C_ = gline(GW-.05, .56), gline(-GW+.05, .56), gline(0, .56); mb = MB(); g = MB()
    for i, s in ((0, -1), (3, 1)):
        d = ((GP[1]-GP[0]) if i == 0 else (GP[3]-GP[2])).normalized()*(-1 if i == 0 else 1); mb.face((G0[i]+UP*(ZE-.05), G1[i]+UP*(ZE-.05), C_[i]+UP*(ZR-.03)), mul("a49bb8", .95), d); y = V((-d.y, d.x, 0)); c = C_[i]+UP*(ZE+.16)+d*.012; g.face([c+y*math.cos(a)*.095+UP*math.sin(a)*.095 for a in (2*math.pi*j/7 for j in range(7))], "ice", d)
        for w in (G0, G1): b.append(rail(w[i]+d*.05+(w[i]-C_[i]).normalized()*.10+UP*(ZE-.07), C_[i]+d*.05+UP*(ZR+.03), .07, .10, SLATEL, up=d, seed=i))
    b += [mb.obj(), g.obj("glow_frost")]
    # ---- two lanterns under the south eave
    lamps = []
    for i, (k, u) in enumerate(((0, .52), (2, .50))): e = gline(GW-.03); p = e[k].lerp(e[k+1], u)+UP*(ZE-.09); b.append(rail(p+UP*.03, p-UP*.02, .05, .05, "iron")); lamps.append((p, place(lantern(1.7, "frost", "iron"), p)))
    b += [tube([L[3]-V((.18, -.10, 0))+UP*(ZR), L[3]-V((.18, -.10, 0))+UP*(ZR+1.02)], [.026, .018], METAL(), 5, "metal")]
    base = strip_down(part(b, "Base"), -.9); F = L[3]-V((.18, -.10, 0))+UP*(ZR+.88); pn, k_ = pennant(F, .52, .22, 3, base, T=TI, c=VIOLET, trim=SILVER, ang=-20); idle.update(k_)
    for i, (p, o) in enumerate(lamps): o = part([o], "Lamp%d" % (i+1), p, base); idle[o] = {"rot": sweep(lambda t: (7*math.sin(2*math.pi*t/TI+i), 5*math.sin(2*math.pi*t/TI+i), 0), TI, 8)}
    # ---- the empty pillar: a crow's nest with stolen silver (his place with A2)
    q = GP[0]+UP*ZP; n = [place(lathe([(.20, 0), (.30, .06), (.31, .15), (.24, .17), (.17, .09), (0, .07)], color=lambda p, n: tone("7a5b40", .22, .8, R), sides=11, bevel=0), q)]
    for i in range(9): a = 40*i; n.append(tube([q+hx(.29, a-24, .08+.05*(i % 3)), q+hx(.35, a+8, .12+.03*(i % 2)), q+hx(.33, a+36, .10+.06*(i % 2))], [.016, .018, .008], tone("8d6b49", .2), 4))
    n += [ball(.085, q+V((.06, -.04, .14)), "9fc3c9", (1, .8, .9), 1), place(torus(.075, .02, color=SILVER, seg=8, sides=4), q+V((-.09, .04, .17)), (40, 20, 0)), tube([q+V((-.05, -.10, .12)), q+V((-.13, -.22, .26)), q+V((-.15, -.25, .30))], [.012, .013, .035], METAL(), 5, "metal")]; part(n, "NotA2", q, base)
    # ---- three of them: he who leaps, he who is bored (he looks at the player), he who keeps watch
    for nm, bored in (("Leaper", False), ("G1", True), ("G3", False)):
        me = part(sit(gbody(bored), nm), nm, SEAT[nm]+UP*ZP, base); h = part(sit(put(horned(), rot=(0, 13 if bored else 0, 0)), nm, NECK), nm+"Head", world_(NECK, nm), me); w = {}
        for s, z in ((-1, "L"), (1, "R")): w[s] = part(sit(gwing(s), nm, BACK(s)), nm+z, world_(BACK(s), nm), me)
        ph = dict(Leaper=0, G1=2, G3=4)[nm]; f = lambda t, a, p=0: a*math.sin(2*math.pi*t/TI+ph+p); ax = Matrix.Rotation(math.radians(YAW[nm]), 3, "Z") @ V((0, 1, 0))
        idle[h] = {"rot": sweep(lambda t: (f(t, 3), 0, f(t, 6 if bored else 15)), TI, 16)}
        about = lambda a, ax=ax: [math.degrees(x) for x in Matrix.Rotation(math.radians(a), 3, ax).to_euler()]
        for s in (-1, 1): idle[w[s]] = {"rot": sweep(lambda t: about(s*(3+f(t, 3))), TI, 8)}
        if nm != "Leaper":          # they look after him; the bored one like an owl, over his shoulder
            far = 150 if bored else 58; fire[h] = {"rot": sweep(lambda t: ((14 if not bored else 6)*ease(.35, .6, t)*(1-ease(1.25, 1.7, t)), 0, far*ease(.35, .62, t)*(1-ease(1.25, 1.75, t))), T, 38)}
            for s in (-1, 1): fire[w[s]] = {"rot": sweep(lambda t: about(s*(3+f(0, 3)+22*math.sin(math.pi*ease(.32, .62, t))*(1 if t < .7 else 0))), T, 38)}
            continue
        def leap(t):          # where he is, how he leans, how squat he is, how open his wings are
            if t < .30: u = ease(0, .26, t); return V((0, -.10*u, 0)), 9*u, 1-.20*u, 26*u
            if t < .46: u = (t-.30)/.16; return V((0, -.10+.95*u, .95*u-.25*u*u)), 9-16*u, .80+.30*min(1, u*2), 26+64*min(1, u*1.4)
            if t < 1.18: return V((0, .85, .70)), -4, 1, 80
            u = min(1, (t-1.18)/.34); y = 1-u; s_ = max(0, 1-abs(t-1.56)/.10); return V((0, .80*y*y, .95*y*(1-.25*u))), 14*y, 1-.16*s_, 84*(1-ease(1.42, 1.78, t))+10*math.sin(t*26)*y
        gone = lambda t: .001 if .455 < t < 1.17 else 1; S = [i/30 for i in range(58)]
        for ks, D_ in ((fire, 0),): ks[me] = {"loc": [(t, leap(t)[0]) for t in S], "rot": [(t, (leap(t)[1], 0, 0)) for t in S], "scale": [(t, tuple(gone(t)*x for x in (1+.5*(1-leap(t)[2]), 1, leap(t)[2]))) for t in S]}; ks[h] = {"rot": [(t, (-leap(t)[1]*.8, 0, f(0, 15)*(1-ease(0, .2, t))+f(0, 15)*ease(1.6, 1.9, t))) for t in S]}; [ks.__setitem__(w[s], {"rot": [(t, about(s*(3+leap(t)[3]*.95))) for t in S]}) for s in (-1, 1)]
    empty("Muzzle", SEAT["Leaper"]+V((0, .85, ZP+1.05)), base); e = empty("Eager", SEAT["Eager"]+UP*ZP, base); both.update(fire); d = Matrix.Rotation(math.radians(0), 3, "Z") @ V((0, 1, 0)); empty("Muzzle2", SEAT["Eager"]+V((0, .85, ZP+.95)), base)
    def hop(t): return leap(max(0, min(T, t-.16)))
    S = [i/30 for i in range(58)]; both[e] = {"loc": [(t, hop(t)[0]) for t in S], "rot": [(t, (hop(t)[1], 0, 0)) for t in S], "scale": [(t, tuple((.001 if .615 < t < 1.33 else 1)*x for x in (1, 1, hop(t)[2]))) for t in S]}
    # ---- level 2: a silver comb on the ridge, violet cloths under the eave. Level 3: a dormer with a rose of light, pinnacles on both ends
    L2 = []; dirs = [(L[k+1]-L[k]) for k in range(3)]
    for k in range(3): m = (L[k]+L[k+1])/2; c0, w = (.36, dirs[k].length-.95) if k != 1 else (0, dirs[k].length-.78); m += (V((0, 0, 0)) if k == 1 else dirs[k].normalized()*(-.31 if k == 0 else .31)); L2.append(place(crest(w, .08, .26, 4 if k != 1 else 3, "e3e9f4", .06), m+UP*(ZR+.06), (0, 0, math.degrees(math.atan2(dirs[k].y, dirs[k].x)))))
    e = gline(GW+.03)
    for k, u in ((0, .77), (1, .5), (2, .20)): p = e[k].lerp(e[k+1], u); L2.append(place(flag(.44, .50), p+UP*(ZE-.07), (0, 0, math.degrees(math.atan2(dirs[k].y, dirs[k].x))+180)))
    for i in range(4): L2.append(cbox((.76, .76, .045), GP[i]+UP*(ZP-.055), METAL(), (0, 0, -30 if i in (0, 3) else 0), .012, kind="metal"))
    lv = part(L2, "Lv2", (0, 0, 0), base); L3 = []; m = (GP[1]+GP[2])/2; n_ = V((math.sin(math.radians(30)), -math.cos(math.radians(30)), 0)); ang = 30+180
    D_ = [cprism([(-.34, 0), (.34, 0), (.34, .30), (0, .70), (-.34, .30)], .50, (0, 0, 0), lambda p, n: mul(SLATEL, 1.0 if abs(n.y) > .5 else .8), ch=.02)]
    for s in (-1, 1): D_.append(cprism([(s*.46, .20), (0, .74), (0, .84), (s*.50, .27)][::s], .66, (0, .02, 0), lambda p, n: mul(TILES[1], 1.25 if n.z > .3 else .8)))
    g = MB(); g.face([V((.19*math.cos(a), .262, .31+.19*math.sin(a))) for a in (2*math.pi*j/12 for j in range(12))], "ice", (0, 1, 0)); D_ += [g.obj("glow_frost"), place(torus(.20, .032, color=SILVER, seg=12, sides=4), (0, .262, .31), (90, 0, 0))]+[tube([hx(.05, a) , hx(.19, a)], [.014, .014], SILVER, 4, "metal") for a in range(0, 360, 60)][:0]
    D_ += [place(rail((-.19, 0, 0), (.19, 0, 0), .026, .02, SILVER), (0, .272, .31), (0, a, 0)) for a in (0, 60, 120)]+[place(finial(0, .8, SILVER), (0, .30, .82))]; L3 += put(D_, m+n_*.30+UP*(ZE+.02), (0, 0, ang))
    for i, s in ((0, 1), (3, -1)):
        for w in (gline(GW-.02, .52), gline(-GW+.02, .52)): p = w[i]; L3 += [cbox((.17, .17, .34), p+UP*(ZE-.04), lambda q, n: mul(SLATEL, .95), (0, 0, -30), .02), place(cone(.125, .40, (0, 0, 0), lit(TILES[3], 1.3, .9), 4, bevel=0, spin=.5), p+UP*(ZE+.29), (0, 0, -30)), cone(.045, .16, p+UP*(ZE+.63), METAL(), 4, bevel=0, kind="metal")]
    l3 = part(L3, "Lv3", (0, 0, 0), lv); clip("idle", TI, idle, loop=True); clip("fire", T, fire); clip("fire2", T, both); shade_big(reach=.7, ao=.42)
    print("NOTE gargoyle_ledge", tris(), "triangles; Foot", count_(foot), "Lv2+3", count_(lv), "one of them", count_(bpy.data.objects["Leaper"])); export("towers", "gargoyle_ledge")
def ledge_trim(T_):
    m = {}; three = ("Leaper", "G1", "G3"); black = METAL("4a4f62")
    # A1: black iron on their paws, a hook of iron on every wing
    for n in three:
        L = []
        for s in (-1, 1):
            for c, d in (((s*.215, .24, .06), .11), ((s*.13, .32, .06), .10)):
                if n == "G1" and s > 0 and d == .10: continue
                for x in (-.045, 0, .045): L.append(tube([V(c)+V((x, -.05, .03)), V(c)+V((x*1.3, d*.6, .03)), V(c)+V((x*1.4, d, -.09))], [.030, .026, 0], black, 4, "metal"))
        m["A1_"+n] = sit(L, n)
        for s, z in ((-1, "L"), (1, "R")): q = lambda x, y, z_: V((s*x, y, z_)); m["A1_"+n+z] = sit([tube([q(.27, -.15, .52), q(.30, -.16, .62), q(.36, -.06, .76), q(.47, .02, .74), q(.52, .03, .62)], [.050, .062, .050, .036, 0], black, 5, "metal"), tube([q(.255, -.145, .49), q(.265, -.15, .53)], [.072, .072], METAL(), 6, "metal")], n, BACK(s))
    # B1: wings that go on where the old ones end: another span of skin, silver fingers
    for n in three:
        for s, z in ((-1, "L"), (1, "R")):
            q = lambda x, y, z_: V((s*x, y, z_)); T0 = q(.30, -.16, .60); T1 = q(.52, -.22, .86); F = [q(1.06, -.30, .58), q(1.00, -.28, .10), q(.76, -.20, -.20)]; O = [T1, F[0], F[1], F[2], q(.52, -.13, -.12)]; mb = MB()
            for i in range(4):
                a, e = O[i], O[i+1]; h = ((a+e)/2).lerp(T0, .17 if i else .05)
                for f in (1, -1): y = V((0, .016*f-.01, 0)); mb.face([T0+y, a+y, h+y, e+y], mul(VIOLET, (1.0, .82, .95, .75)[i]*(1 if f < 0 else .75)), (0, f, .1))
            m["B1_"+n+z] = sit([spare(mb.obj()), tube([T0-(T1-T0)*.2, T1, T1+q(.02, .05, .13)], [.050, .040, 0], METAL("e3e9f4"), 4, "metal")]+[tube([T0, f_+(f_-T0)*.12], [.032, .010], METAL("e3e9f4"), 4, "metal") for f_ in F], n, BACK(s))
    # A2: the fourth, small and eager. B2: a ball and chain for everybody
    b = sit(gbody(False, 240), "Eager", k=.80)+sit(put(horned(140), rot=(16, 0, 0)), "Eager", NECK, .80)
    for s in (-1, 1): b += sit(put(gwing(s), rot=(0, s*30, 0)), "Eager", BACK(s), .80)
    m["A2_Eager"] = b
    for n, d in (("Leaper", V((-.10, -.60, 0))), ("G1", V((-.12, -.62, 0))), ("G3", V((-.20, -.60, 0)))):
        c = world_(NECK+V((0, .01, -.02)), n); a = c+V((d.x, d.y, 0))*.40+UP*.02; q = SEAT[n]+d+UP*(ZP-.24); m["B2_"+n] = [place(torus(.225, .045, color="4a4f62", seg=10, sides=4), c, (-24*(1 if n != "G1" else -1), 0, 0)), chain(a, V((d.x, d.y*.86, 0))+SEAT[n]+UP*(ZP+.10), .02, .20, .13, .03), ball(.205, q, lambda p, n_: mul("4a4f62", 1.7 if n_.z > .6 else 1.1 if n_.z > 0 else .7), detail=2, kind="metal"), place(torus(.07, .02, color=SILVER, seg=7, sides=3), q+UP*.21, (90, 0, 90))]
    # A3: the offering box before the second pillar. B3: a hole in the paving where they land, and the bill for it on the pillar
    p = GP[1]+V((.02, -.52, TOP)); b = [cbox((.46, .32, .34), p, METAL(), ch=.02, kind="metal"), cbox((.52, .38, .06), p, METAL("7f879b"), ch=0, kind="metal"), cprism([(-.20, 0), (.20, 0), (.06, .17), (-.06, .17)], .52, p+UP*.34, METAL("d5dbe8"), (0, 0, 90), ch=.015, kind="metal"), cbox((.24, .035, .012), p+UP*.507, INK, ch=0), cbox((.10, .10, .30), p+V((0, .20, .34)), OAKD, ch=0), cbox((.34, .06, .24), p+V((0, .18, .58)), OAKL, ch=.02)]
    b += [aim(lathe([(.075, 0), (.085, .012), (.075, .026), (0, .026)], color="f2c44e", sides=9, bevel=0, kind="metal"), p+V((0, .15, .70)), (0, -1, 0)), aim(lathe([(.052, 0), (.06, .012), (.05, .022), (0, .022)], color="f2c44e", sides=8, bevel=0, kind="metal"), p+V((.02, 0, .55)), (.8, -.3, .5))]+put(padlock(.13), p+V((0, -.18, .17)), (0, 0, 180)); m["A3"] = b
    c = GP[2]+V((.02, -.08, TOP)); mb = MB(); R = random.Random(3); mb.face([c+hx(.42 if i % 2 else .30, 30*i, .012) for i in range(12)], INK, UP); mb.face([c+hx(.27 if i % 2 else .18, 30*i, .018) for i in range(12)], "15161f", UP); b = []
    for i in range(9): a = 40*i+8; b.append(place(cprism([(-.12, 0), (.11, 0), (.09, .16+.05*(i % 3)), (-.06, .21)], .085, (0, 0, 0), lambda p_, n: mul("a3aabd", 1.15 if n.z > .2 or n.y > .5 else .8)), c+hx(.40, a, -.02), (-38 if i % 2 else -24, R.uniform(-9, 9), a-90)))
    for i in range(6): a = 60*i+25; d = hx(1, a); y = V((-d.y, d.x, 0)); mb.face((c+d*.38-y*.035+UP*.016, c+d*.38+y*.035+UP*.016, c+d*.60+y*.05+UP*.014), INK, UP); mb.face((c+d*.60+UP*.015, c+d*.52+y*.045+UP*.015, c+d*.74-y*.03+UP*.014), INK, UP)
    q = GP[1]+V((0, -.222, TOP+.62))
    for g_ in range(2):          # one stroke for each landing, every fifth across
        for i in range(4): x = -.155+.17*g_+.035*i; mb.face([q+V(v) for v in ((x-.008, 0, .02), (x+.008, 0, .02), (x+.010, 0, .15), (x-.006, 0, .15))], "f6f1e4", (0, -1, 0))
        if not g_: mb.face([q+V(v) for v in ((-.18, -.002, .05), (-.18, -.002, .035), (-.03, -.002, .115), (-.03, -.002, .13))], "f6f1e4", (0, -1, 0))
    m["B3"] = b+[mb.obj()]; return m
# ================================================================ a raven in a coat
FEA = lambda p, n: mul("33364c", 1.9 if n.z > .45 else 1.25 if n.z > 0 else .8)
RN, RS = V((0, .02, .63)), V((.145, 0, .545))          # neck, shoulder
def plume(a, b, w=.07, c="33364c", e="6b7396", up=UP):
    """One black feather from a to b, folded along its middle: 4 triangles a side."""
    a, b = V(a), V(b); d = b-a; y = V(up).cross(d).normalized()*w; n = d.cross(y).normalized()*w*.35; n = n if n.z > 0 else -n; m = a+d*.62; mb = MB()
    for s in (1, -1): mb.face((a, m+y*s, b, m+n), [mul(c, 1.0), e if s > 0 else mul(c, 1.5), mul(c, 1.5), mul(c, 1.25)], n+y*s*.4)
    mb.face((a, m+y, b, m-y), mul(c, .7), -n); return spare(mb.obj())
def raven(coat=VIOLET, brows=True):
    """{body, head, arm}: a raven who stands upright, .95 high, his feet at the origin, facing +Y. A long coat with a high collar and silver buttons, a great pale beak. Head and arm have their joints at the origin."""
    N = 10; mb = MB(); R = [(.10, .215), (.30, .172), (.46, .158), (.575, .115), (.63, .060)]; q = lambda i, j: V((math.cos(2*math.pi*(i+.5)/N)*R[j][1], math.sin(2*math.pi*(i+.5)/N)*R[j][1]*.92, R[j][0]-(.045 if j == 0 and i % 2 else 0)))
    for j in range(4):
        for i in range(N): front = i == 2; c = mul("e4e0ee", .8) if front else mul(coat, (1.22 if i % 2 else .86)*(.82+.10*j)); mb.face((q(i, j), q(i+1, j), q(i+1, j+1), q(i, j+1)), c, (q(i, j)+q(i+1, j))*.5-UP*q(i, j).z)
    b = [spare(mb.obj()), lathe([(.112, .565), (.150, .700), (.128, .690), (.10, .60)], color=lambda p, n: mul(coat, 1.35 if n.z > .3 else 1.05), sides=9, bevel=0), place(lathe([(.184, .275), (.176, .328)], color=INK, sides=N, bevel=0, spin=.5), scale=(1, .92, 1))]
    b += [cbox((.05, .02, .05), (0, .165, .275), METAL(), ch=0, kind="metal")]+[cbox((.026, .02, .026), (0, y, z), METAL(), ch=0, kind="metal") for y, z in ((.158, .40), (.146, .47))]
    for s in (-1, 1): b += [tube([(s*.075, 0, .16), (s*.080, -.01, .02)], [.024, .020], "a59cae", 4)]+[tube([(s*.080, -.02, .02), (s*(.080+t), .115, .012)], [.022, .008], "a59cae", 3) for t in (-.045, .045)]
    b += [plume((x*.4, -.13, .36), (x*1.3, -.44+abs(x)*.5, .06), .075) for x in (-.13, .13, 0)]
    h = [ball(.128, (0, .02, .085), FEA, (.95, 1.05, 1.02), 2), tube([(0, .10, .095), (0, .225, .090), (0, .345, .005)], [.066, .047, 0], lambda p, n: mul("d8cfbd", 1.12 if n.z > .1 else .78), 6), tube([(0, .10, .040), (0, .25, .020)], [.044, .006], mul("d8cfbd", .62), 4)]
    for s in (-1, 1):
        h += [ball(.034, (s*.075, .105, .125), detail=1, kind="glow_frost")]
        if brows: h.append(plume((s*.018, .150, .142), (s*.140, .045, .205), .035, "33364c", "6b7396"))
    h += [plume((x, -.03, .17), (x*2.1, -.22, .13+t), .05) for x, t in ((-.05, .02), (.05, .02), (0, .07))]
    def arm(s, el, ha):
        """A wide sleeve, feathers for fingers, from the shoulder (the origin) over el to ha."""
        el, ha = V(el), V(ha); d = (ha-el).normalized(); u = V((0, 0, 1)) if abs(d.z) < .8 else V((0, -1, 0)); y = d.cross(u).normalized(); return [tube([(0, 0, .015), el, ha], [.062, .066, .078], lambda p, n: mul(coat, 1.25 if n.z > .3 else .9), 6), tube([ha-d*.02, ha+d*.025], [.086, .080], METAL(), 6, "metal")]+[plume(ha, ha+d*.17+y*t, .034, up=u) for t in (-.055, 0, .055)]
    return dict(body=b, head=h, arm=arm)
def tophat(k=1.0, band=VIOLET):
    """A crooked black hat with a violet band, its brim at the origin."""
    c = lambda p, n: mul("3a3d52", 1.9 if n.z > .6 else 1.0); return put([lathe([(.165, 0), (.170, .016), (.092, .026)], color=c, sides=10, bevel=0), lathe([(.092, .02), (.086, .12), (.104, .215), (.092, .225), (0, .215)], color=c, sides=9, bevel=0), lathe([(.094, .03), (.092, .075)], color=band, sides=9, bevel=0)], k=k)
# ================================================================ Black Ferry
FA = -21.9; FO = V((.50, -.195, 0)); FR = Matrix.Rotation(math.radians(FA), 3, "Z"); fw = lambda p: FO+FR @ V(p); fput = lambda L: put(L, FO, (0, 0, FA))          # the boat is built with its bow along +X, then laid on its hexagons
HB = lambda x: float(np.interp(x, (-3.0, -2.4, -1.6, -.8, 0, .8, 1.6, 2.3, 2.75, 3.0), (.93, 1.14, 1.25, 1.22, 1.06, .83, .58, .33, .13, .04)))
HZ = lambda x: float(np.interp(x, (-3.0, -2.4, -1.2, 0, 1, 2, 2.6, 3.0), (1.20, 1.02, .84, .82, .88, 1.08, 1.34, 1.62))); HL = lambda x: float(np.interp(x, (-3, 1.8, 2.5, 3.0), (.15, .15, .26, .60)))
XS = [-3.0, -2.4, -1.7, -1.0, -.3, .4, 1.0, 1.6, 2.15, 2.6, 3.0]; HULL = ("39405a", "444c6a", "39405a", "4d5474"); MAN = V((-2.42, .12, .66)); MK = 1.42; FT = 3.0
def side(x, t, s, d=0.0):
    """A point of the hull: t = 0 at the bottom, 1 at the gunwale."""
    b = HB(x)*(.62+.38*t**.7)+d; return V((x, s*b, HL(x)+(HZ(x)-HL(x))*t))
def hull():
    mb = MB(); n = 4
    for s in (-1, 1):
        for r in range(n):          # lapped boards: each stands out over the one below it and has a light upper edge
            for i in range(len(XS)-1):
                a, b = XS[i], XS[i+1]; t0, t1 = r/n, (r+1)/n; c = mul(HULL[r], 1+.10*math.sin(i*5+r*3)); p = (side(a, t0, s, .045), side(b, t0, s, .045), side(b, t1, s, .012), side(a, t1, s, .012)); mb.face(p, [mul(c, 1.25)]*2+[mul(c, .92)]*2, (0, s, 0)); mb.face((side(a, t0, s, .0), side(b, t0, s, .0), p[1], p[0]), mul(c, .45), (0, 0, -1))
                if r == 0: continue
                mb.face((side(a, t0, s, .045), side(b, t0, s, .045), side(b, t0, s, .045)+UP*.03+V((0, s*.004, 0)), side(a, t0, s, .045)+UP*.03+V((0, s*.004, 0))), mul(c, 2.0), (0, s, .3))
        for i in range(len(XS)-1):          # the inside, lighter than the hull, so that one looks into a boat and not into a hole
            a, b = XS[i], XS[i+1]; w = V((0, -s*.07, 0)); mb.face((side(a, .10, s)+w, side(b, .10, s)+w, side(b, 1, s)+w, side(a, 1, s)+w), [mul("665c78", .52)]*2+[mul("665c78", 1.0)]*2, (0, -s, .3))
    for t0, t1, c in ((0, .5, HULL[0]), (.5, 1, HULL[1])): mb.face((side(-3, t0, 1, .02), side(-3, t0, -1, .02), side(-3, t1, -1, .02), side(-3, t1, 1, .02)), mul(c, 1.1), (-1, 0, 0))
    mb.face((side(-2.95, .1, 1), side(-2.95, .1, -1), side(-2.95, 1, -1), side(-2.95, 1, 1)), mul("665c78", .75), (1, 0, 0)); return mb.obj(name="hull")
def ferry():
    foot = dusk(pave("black_ferry", seed=9, front=False, hide=lambda x, y: (lambda q: abs(q.x) < 2.9 and abs(q.y) < HB(q.x)*.84)(FR.inverted() @ (V((x, y, 0))-FO)))); idle, fire, back = {}, {}, {}; TI = 3.2; TB = 1.6; b = [hull()]
    # ---- the boat: rail, floor, bench, the deck at the stern, the high curved bow with its lantern
    for s in (-1, 1):
        for i in range(len(XS)-1): p, q = side(XS[i], 1, s, -.03), side(XS[i+1], 1, s, -.03); b.append(rail(p+UP*.02, q+UP*.02, .13, .085, "a6adc0", seed=i))
    b.append(rail(side(-3, 1, -1)+UP*.02, side(-3, 1, 1)+UP*.02, .13, .10, "a6adc0", seed=3)); f = MB(); R = random.Random(5)
    for i in range(9):          # floor boards along the boat
        y0, y1 = -.74+.165*i, -.74+.165*(i+1)-.014; xe, xf = (max(x for x in [j*.03 for j in range(-60, 85)] if HB(x)*.62 > abs(y_)) for y_ in (y0, y1)); c = tone("77687a", .13, .8, R); f.face((V((-2.0, y0, .33)), V((xe, y0, .33)), V((xf, y1, .33)), V((-2.0, y1, .33))), [mul(c, .9), mul(c, 1.1), mul(c, 1.1), mul(c, .9)], UP)
    f.face([V((x, s*HB(x)*.72, .315)) for x, s in ((-2.0, -1), (-.5, -1), (1, -1), (2.4, -1), (2.4, 1), (1, 1), (-.5, 1), (-2.0, 1))], "2b2430", UP); b.append(f.obj())
    for x in (-1.25, .10, 1.30, 2.0):          # ribs
        for s in (-1, 1): b.append(rail(side(x, .15, s, -.10), side(x, .97, s, -.10), .10, .07, "8a7f98", up=(1, 0, 0), seed=int(x*9)))
    b += [cbox((.34, HB(1.25)*1.72, .07), (1.25, 0, .60), lit("a07d63", 1.2), ch=.015)]+[cbox((.10, .10, .28), (1.25, y, .33), OAKD, ch=0) for y in (-.35, .35)]
    for i in range(5): x = -2.86+.205*i; b.append(cbox((.195, HB(x)*1.80, .06), (x, 0, .61), tone("77687a", .12, .8, R), ch=0))
    b.append(cbox((.06, HB(-1.98)*1.78, .34), (-1.98, 0, .30), OAKD, ch=0))
    ST = [(2.72, .22), (3.02, .75), (3.16, 1.35), (3.12, 1.95), (2.86, 2.32), (2.52, 2.36), (2.36, 2.18)]; W = [.13, .13, .115, .10, .085, .07, .045]; mb = MB()          # the stem: a dark plank that ends in a curl, silver on its back
    P = [V((x, 0, z)) for x, z in ST]
    for i in range(len(P)-1):
        d0, d1 = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(), (P[min(i+2, len(P)-1)]-P[i]).normalized(); n0, n1 = V((d0.z, 0, -d0.x)), V((d1.z, 0, -d1.x)); w0, w1 = W[i], W[i+1]; y = V((0, .075, 0)); A = (P[i]-n0*w0, P[i]+n0*w0, P[i+1]+n1*w1, P[i+1]-n1*w1)
        for s in (-1, 1): mb.face([p+y*s for p in A], [mul("39405a", 1.0), mul("39405a", 1.6), mul("39405a", 1.6), mul("39405a", 1.0)], (0, s, 0))
        mb.face((A[1]-y*1.35, A[1]+y*1.35, A[2]+y*1.35, A[2]-y*1.35), mul(SILVER, 1.05), n0); mb.face((A[0]-y, A[0]+y, A[3]+y, A[3]-y), mul("39405a", .9), -n0)
        for s in (-1, 1): mb.face((A[1]+y*1.35*s, A[2]+y*1.35*s, A[2]+y*s-n1*.03, A[1]+y*s-n0*.03), mul(SILVER, .8), (0, s, 0))
    b.append(mb.obj()); b += [torus(.13, .035, (-1.62, -.72, .36), ROPE[0], (0, 0, 0), 9, 4, "vc"), torus(.12, .035, (-1.62, -.72, .42), ROPE[1], (0, 0, 40), 9, 4, "vc")]
    boat = strip_down(part(fput(b), "Boat", FO), -.93); hk = fw((2.36, 0, 2.17)); ln = place(lantern(3.0, "frost", "iron"), hk); ln = part([ln], "Lantern", hk, boat)
    # ---- the ferryman: hat, coat, a pole longer than he needs, a small lantern with which he beckons
    rv = raven(); turn = FA-90+14; at = fw(MAN); me = lambda L, o=(0, 0, 0): put(put(L, o), at, (0, 0, turn), MK); wp = lambda p: at+Matrix.Rotation(math.radians(turn), 3, "Z") @ (V(p)*MK); bd = rv["body"]+put(rv["arm"](-1, (-.10, .09, -.10), (-.115, .20, -.02)), V((-RS.x, 0, RS.z)))
    bd += [tube([(-.285, .235, -.08), (-.285, .235, 1.42)], [.020, .017], lambda p, n: mul("b08a5e", 1.2 if n.x < 0 else .85), 5), tube([(-.285, .235, 1.40), (-.285, .235, 1.47)], [.03, .03], METAL(), 5, "metal")]
    man = part(me(bd), "Ferryman", at, boat); hd = part(me(rv["head"]+put(tophat(1.05), (0, -.015, .175), (-9, 7, 0)), RN), "FerrymanHead", wp(RN), man); AR = V((RS.x, 0, RS.z)); ha = V((.12, .22, .02)); arm = part(me(rv["arm"](1, (.10, .08, -.09), ha), AR), "FerrymanArm", wp(AR), man)
    lp = wp(AR+ha+V((.02, .11, .0))); lh = part([place(lantern(1.55, "frost", "iron"), lp)], "HandLantern", lp, arm)
    empty("Seat", fw((.35, 0, .34)), boat)
    # ---- what stays when the boat is gone: a post with a rope and the price of the journey, two silver coins; the fog
    p0 = V((-.12, -1.58, TOP)); st = [cbox((.15, .15, .95), p0-UP*.02, OAK, (0, 0, 12), .02, .9), cbox((.58, .07, .36), p0+V((0, -.04, .62)), OAKL, (0, -5, 12), .02)]+[aim(lathe([(.105, 0), (.118, .014), (.104, .032), (0, .032)], color=lambda p, n: mul("f2c44e", 1.1 if abs(n.y) > .5 else .8), sides=10, bevel=0, kind="metal"), p0+V((x, -.075+x*.2, .80+x*.08)), (.2, -1, .12)) for x in (-.135, .135)]+[cone(.12, .12, p0+UP*.92, METAL(), 4, bevel=0, kind="metal", spin=.5)]
    p1 = V((-1.55, 2.02, TOP)); st += [cyl(.115, .62, p1-UP*.02, lit("6f503c", 1.6, .85), .10, 8, bevel=0), lathe([(.13, .54), (.13, .62), (0, .68)], p1, METAL(), 8, bevel=0, kind="metal"), lash(p1+UP*.30, UP, .115, 3, .035, 8), tube([p1+UP*.30, (p1+fw(side(-1.7, 1, 1)))/2+UP*-.05, fw(side(-1.7, 1, 1))+UP*.03], [.026]*3, ROPE[0], 4)]
    base = part(st, "Base"); parent(boat, base); fc = lambda p, n: mix("6f77ab", "c9d0ee", max(0, min(1, .25+.42*n.z+.8*(p.z-TOP)))); fh = lambda p, n: mix("666ea2", "d6dcf4", max(0, min(1, .02+.34*n.z+.46*(p.z-TOP)))); C6 = shapes.centres("black_ferry")
    inside = lambda q, m: any(max(abs((q.x-cx)*math.cos(math.radians(a))+(q.y-cy)*math.sin(math.radians(a))) for a in (30, 90, 150)) < .866-m for cx, cy in C6); fg, hi = [], []; R = random.Random(12)
    for s_ in (-1, 1):
        for i in range(17):          # a low bank of fog laps round the hull; it stays on its own hexagons
            x = -3.05+.375*i; r = .30+.09*math.sin(i*2.1+s_); w = HB(x)*.66+.24
            while w > .1 and not inside(fw((x, s_*w, 0)), r*.62): w -= .04
            if w > HB(x)*.60: fg.append(place(ball(1, detail=2), fw((x, s_*w, TOP)), (0, 0, i*31), (r*1.25, r*1.05, .15+.10*abs(math.sin(i*1.7+s_)))))
    for i, (x, y, r) in enumerate(((-2.2, .1, .92), (-1.2, .1, 1.02), (-.2, 0, .98), (.8, 0, .88), (1.7, 0, .74), (2.5, 0, .58))): hi.append(place(ball(1, detail=2), fw((x, y, TOP)), (0, 0, i*47), (r, r*.95, r*1.15)))
    for i in range(27):          # the heads of the cloud, the largest over the stern
        x = -2.85+.215*i; s_ = (-1, 1, 0)[i % 3]; k = 1-.075*(x+2.85); r = (.30+.20*R.random())*(.72+.35*k); hi.append(place(ball(1, detail=2), fw((x, s_*(HB(x)*.62+.10)+R.uniform(-.1, .1), TOP+(.30+.35*R.random() if s_ else .98*k+.22+.18*R.random()))), (0, 0, i*31), (r*1.1, r*1.1, r)))
    def cloud(L, vx, n, fc=fc):          # melted into one skin; nobody sees its lower side
        o = fuse(L, vx, fc, n, 2); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f_ for f_ in bm.faces if f_.calc_center_median().z < TOP-.02], context="FACES"); bm.to_mesh(o.data); bm.free(); return spare(o)
    fg, hi = [cloud(fg, .07, 1000)], [cloud(hi, .085, 900, fh)]
    fog = part(fg, "Fog", FO, base); high = part(hi, "FogHigh", FO, base); high.data.transform(Matrix.Diagonal((.01, .01, .01, 1)))          # at rest it is as small as a pea under the boat
    pn, k_ = pennant(fw((-2.93, -.80, 2.0)), .74, .30, 3, boat, T=TI, c=VIOLET, trim=SILVER, ang=FA+165); idle.update(k_); pole = part([place(tube([(-2.93, -.80, 1.1), (-2.93, -.80, 2.18)], [.036, .026], METAL(), 5, "metal"), FO, (0, 0, FA))], "Staff", fw((-2.93, -.8, 1.1)), boat)
    # ---- how it moves
    si = lambda t, a, p=0, n=1: a*math.sin(2*math.pi*n*t/TI+p); ax = lambda a, d: [math.degrees(x) for x in Matrix.Rotation(math.radians(a), 3, FR @ V(d)).to_euler()]
    idle[boat] = {"rot": sweep(lambda t: ax(si(t, .8), (1, 0, 0)), TI, 16), "loc": sweep(lambda t: (0, 0, .02+si(t, .02, 1)), TI, 16)}; idle[fog] = {"scale": sweep(lambda t: (1+si(t, .02), 1+si(t, .02, 1), 1+si(t, .16, 2)), TI, 16), "rot": sweep(lambda t: (0, 0, si(t, 1.2)), TI, 16)}
    idle[ln] = {"rot": sweep(lambda t: (si(t, 9), si(t, 7, 1), 0), TI, 16)}; idle[hd] = {"rot": sweep(lambda t: (si(t, 3), 0, si(t, 9, 2)), TI, 16)}; idle[lh] = {"rot": sweep(lambda t: (si(t, 8, 1), si(t, 6), 0), TI, 16)}; idle[arm] = {"rot": sweep(lambda t: ax(si(t, 3, 1)-3*math.sin(1), (0, 1, 0)), TI, 16)}
    gone = lambda t: ease(.80, 1.20, t)*(1-ease(2.10, 2.50, t)); mist = lambda t: ease(.30, .85, t)*(1-.55*ease(1.25, 1.6, t)*(1-ease(1.75, 2.1, t)))*(1-ease(2.35, 2.95, t)); wave = lambda t: -(62*ease(0, .16, t)+18*math.sin(max(0, min(1, (t-.16)/.40))*math.pi*4))*(1-ease(.60, .80, t))
    S = [i/30 for i in range(0, 91)]; fire[boat] = {"loc": [(t, (FR @ V((.9, 0, 0)))*gone(t)+UP*(-1.9*gone(t)+.05*math.sin(t*9)*math.sin(math.pi*min(1, t/.8)) if t < 3 else 0)) for t in S], "scale": [(t, .001 if gone(t) > .985 else 1) for t in S], "rot": [(t, ax(-5*gone(t), (0, 1, 0))) for t in S]}
    fire[fog] = {"scale": [(t, (1+.22*mist(t), 1+.22*mist(t), 1+2.4*mist(t))) for t in S], "rot": [(t, (0, 0, 10*math.sin(math.pi*t/FT)**2)) for t in S]}; fire[high] = {"scale": [(t, 40+64*mist(t) if mist(t) > .02 else 1) for t in S], "loc": [(t, (0, 0, -1.1*(1-mist(t)) if mist(t) > .02 else 0)) for t in S], "rot": [(t, (0, 0, -14*math.sin(math.pi*t/FT)**2)) for t in S]}
    fire[arm] = {"rot": [(t, ax(wave(t), (0, 1, 0))) for t in S]}; fire[hd] = {"rot": [(t, (12*ease(.1, .3, t)*(1-ease(.5, .8, t)), 0, 0)) for t in S]}; fire[ln] = {"rot": [(t, (16*math.sin(t*7)*(1-t/FT), 12*math.sin(t*7)*(1-t/FT), 0)) for t in S]}
    S = [i/30 for i in range(0, 49)]; m2 = lambda t: math.sin(math.pi*min(1, t/1.5))**1.5*.72 if t < 1.5 else 0; back[boat] = {"rot": [(t, ax(4*math.sin(t*9)*(1-t/TB), (1, 0, 0))) for t in S]}; back[fog] = {"scale": [(t, (1+.2*m2(t), 1+.2*m2(t), 1+2.2*m2(t))) for t in S]}; back[high] = {"scale": [(t, 40+60*m2(t) if m2(t) > .02 else 1) for t in S], "loc": [(t, (0, 0, -1.1*(1-m2(t)) if m2(t) > .02 else 0)) for t in S]}; back[arm] = {"rot": [(t, ax(-48*ease(.6, .8, t)*(1-ease(1.2, 1.5, t)), (0, 1, 0))) for t in S]}
    empty("Muzzle", fw((3.0, -.75, .3)), base)
    # ---- level 2: the bow becomes a raven's head, violet cloths over the side. Level 3: a tail of great feathers at the stern, a line of lanterns from end to end
    q = V((2.86, 0, 2.30)); L2 = [place(ball(.25, detail=2, color=FEA), q+V((.06, 0, .06)), (0, 0, 0), (1.15, .85, .95)), tube([q+V((.22, 0, .08)), q+V((.52, 0, .05)), q+V((.80, 0, -.20))], [.135, .10, 0], METAL("e3e9f4"), 6, "metal")]
    for s in (-1, 1): L2 += [ball(.060, q+V((.20, s*.17, .13)), detail=1, kind="glow_frost"), plume(q+V((.32, s*.10, .17)), q+V((-.02, s*.30, .30)), .07)]
    L2 += [plume(q+V((-.02, y, .24)), q+V((-.44, y*2.2, .34+t)), .09) for y, t in ((-.08, 0), (.08, 0), (0, .10))]
    for s in (-1, 1):
        for x in (-1.95, -.65, .65): p, e = side(x, 1, s, .05), side(x+.1, 1, s, .05)-side(x-.1, 1, s, .05); L2.append(place(flag(.62, .46), p+UP*.05, (0, 0, math.degrees(math.atan2(e.y, e.x))+(180 if s < 0 else 0))))
    lv = part(fput(L2), "Lv2", FO, boat); L3 = [cbox((.16, 1.0, .20), (-3.02, 0, 1.12), METAL(), ch=.03, kind="metal")]
    for i, a in enumerate((-58, -35, -12, 12, 35, 58)): f_ = place(EP.feather(1.40-abs(a)*.006, .46, .07, "3c4160" if i % 2 else VIOLET, "c9cfe0"), scale=(1, -1 if a > 0 else 1, 1)); L3 += put(put([f_], rot=(a, 0, 0)), (-3.02, 0, 1.18), (0, -42, 0))
    A_, B_ = V((-3.0, 0, 2.35)), V((2.6, 0, 2.34)); C_ = lambda t: A_.lerp(B_, t)-UP*.55*4*t*(1-t)
    L3.append(tube([C_(i/8) for i in range(9)], [.016]*9, ROPE[1], 3)); L3 += [place(lantern(1.7, "frost", "iron"), C_(t)) for t in (.22, .41, .60, .79)]
    l3 = part(fput(L3), "Lv3", FO, lv); clip("idle", TI, idle, loop=True); clip("fire", FT, fire); clip("back", TB, back); shade_big(reach=.7, ao=.40)
    print("NOTE black_ferry", tris(), "triangles; Foot", count_(foot), "Lv2+3", count_(lv), "Fog", count_(fog)+count_(high), "ferryman", count_(man)); export("towers", "black_ferry")
def ferry_trim(T_):
    m = {}; R = random.Random(6)
    # A1: a second bench with a violet cushion. B1: a pole with far too many signs at the stern
    m["A1_Boat"] = fput([cbox((.52, HB(-.75)*1.72, .08), (-.75, 0, .56), lit("a07d63", 1.2), ch=.015)]+[cbox((.44, .92, .13), (-.75, s*.50, .64), lambda p, n: mul(VIOLET, 1.5 if n.z > .4 else .95), ch=.045) for s in (-1, 1)]+[ball(.035, (-.75, s*.50, .775), METAL(), detail=1, kind="metal") for s in (-1, 1)]+[tube([(-.98, s*.93, .70), (-.98, s*.93, .55)], [.035, .02], SILVER, 4, "metal") for s in (-1, 1)]+[cbox((.10, .10, .24), (-.75, y, .33), OAKD, ch=0) for y in (-.6, .6)])
    p = V((-2.62, .86, .6)); b = [tube([p, p+UP*2.75], [.050, .036], lit("9b7450", 1.25), 6), cone(.075, .13, p+UP*2.74, METAL(), 5, bevel=0, kind="metal")]
    for i, (z, a, l) in enumerate(((2.55, 200, .74), (2.27, 330, .86), (2.02, 95, .70), (1.76, 238, .80), (1.52, 20, .62))):
        o = cprism([(-.10, -.10), (l-.16, -.115), (l, 0), (l-.16, .115), (-.10, .10)], .055, (0, 0, 0), lambda q, n, i=i: mul(("c4a07c", "8d6d5c", "b08a68")[i % 3], 1.25 if n.z > .3 else .95), ch=0); b.append(place(o, p+UP*z, (0, (-9, 7, 4, -13, 10)[i], a))); d = hx(1, a); y = V((-d.y, d.x, 0))
        g = MB()
        for f in (-1, 1): g.face([p+UP*(z+k)+d*u+y*.031*f for u, k in ((.12, -.045), (l-.30, -.045), (l-.30, .045), (.12, .045))], INK, y*f)          # a painted word nobody can read
        b.append(place(g.obj(), (0, 0, 0)))
    m["B1_Boat"] = fput(b)
    # A2: water in the hull and two leaks, a bucket with a hole. B2: a silver chest that will not close any more
    f = MB(); X = [-1.9, -1.2, -.4, .4, 1.2, 1.9, 2.35]; w = lambda x: HB(x)*.86-.05
    for x0, x1 in zip(X, X[1:]):
        for s in (-1, 1): f.face((V((x0, 0, .47)), V((x1, 0, .47)), V((x1, s*w(x1), .47)), V((x0, s*w(x0), .47))), [mix("3c7f8d", "bfe8ea", .12+.10*(int(x0*7) % 3))]*2+["2c5f70"]*2, UP)
    for x, y, r in ((-.3, .35, .20), (.55, -.2, .26), (-1.25, -.45, .22), (1.75, .05, .13)): f.face([V((x+math.cos(a)*r, y+math.sin(a)*r*.7, .478)) for a in (2*math.pi*i/9 for i in range(9))], "a9dfe4", UP); f.face([V((x+math.cos(a)*r*.74, y+math.sin(a)*r*.5, .485)) for a in (2*math.pi*i/9 for i in range(9))], "3c7f8d", UP)
    b = [spare(f.obj())]
    for x in (-1.15, .95): q = side(x, .55, -1, .02); b += [tube([q, q+V((0, -.16, .02)), q+V((0, -.27, -.14)), V((q.x, q.y-.33, .10))], [.050, .055, .060, .085], lit("8fd0da", 1.3, .9), 5), place(ball(.13, detail=1, color="d7f1f3"), V((q.x, q.y-.34, .07)), scale=(1.4, 1.1, .5))]
    k = V((-1.62, .42, .50)); b += [lathe([(.15, 0), (.205, .30), (.18, .30), (.13, .06), (0, .06)], k, lambda p, n: mul("a07d63", 1.1 if (math.atan2(p.y-k.y, p.x-k.x)*3) % 2 < 1 else .8), 9, bevel=0), hoop(.185, k.z+.18, .04, 9, 0, "iron", .012)]; place(b[-1], (k.x, k.y, 0)); b += [tube([k+V((math.cos(t)*.20, 0, .29+math.sin(t)*.19)) for t in (0, .6, 1.2, 1.9, 2.5, 3.14)], [.014]*6, "iron", 4, "metal"), tube([k+V((.17, -.04, .12)), k+V((.30, -.07, .10)), k+V((.36, -.08, -.02))], [.032, .036, .045], "a9dfe4", 5)]
    m["A2_Boat"] = fput(b); c = V((-1.52, -.02, .335)); b = [cbox((.44, .72, .32), c, METAL("8f98ae"), ch=.02, kind="metal")]+[cbox((.47, .07, .34), c+V((0, y, 0)), METAL("e1e6f1"), ch=0, kind="metal") for y in (-.30, 0, .30)]
    lid = [cprism([(-.36, 0), (.36, 0), (.36, .10), (.22, .20), (-.22, .20), (-.36, .10)], .44, (0, .22, 0), METAL("8f98ae"), ch=0, kind="metal")]+[cprism([(-.04, 0), (.04, 0), (.04, .215), (-.04, .215)], .47, (x, .22, 0), METAL("e1e6f1"), ch=0, kind="metal") for x in (-.28, .28)]; b += put(put(lid, rot=(62, 0, 0)), c+V((-.20, 0, .32)), (0, 0, 90))
    b += [place(ball(1, detail=2, color=lambda p, n: tone("f0b93a", .2, .5, R), kind="metal"), c+V((0, 0, .30)), scale=(.19, .32, .15))]
    for i in range(12): a = 47*i; q = c+V((math.cos(math.radians(a))*(.10+.013*i), math.sin(math.radians(a))*(.12+.022*i), .43-.010*i)) if i < 8 else c+V((.30+.09*(i % 2), -.36+.2*(i-8), .02)); b.append(place(cyl(.062, .020, color=lambda p, n: mul("ffd25e", 1.15 if n.z > .3 else .8), sides=7, bevel=0, kind="metal"), q, (R.uniform(-35, 35), R.uniform(-35, 35), 0) if i < 8 else (0, 0, 0)))
    m["B2_Boat"] = fput(b)
    # A3: censers on both sides that pour fog. B3: a tall mast with a great lantern
    b = []; fc = lambda p, n: mix("666d98", "b3badb", max(0, min(1, .35+.6*n.z)))
    for s in (-1, 1):
        q = side(.15, 1, s); h = q+V((0, s*.36, .52)); b += [tube([q+UP*.0, q+V((0, s*.04, .62)), q+V((0, s*.22, .74)), h+UP*.14], [.030, .028, .025, .020], METAL("4a4f62"), 5, "metal"), chain(h+UP*.14, h-UP*.16, 0, .12, .08, .018, up=(1, 0, 0))]; z = h-UP*.36
        b += [lathe([(0, -.13), (.13, -.08), (.19, .04), (.16, .07)], z, METAL(), 9, bevel=0, kind="metal"), lathe([(.17, .07), (.12, .17), (.04, .24), (0, .30)], z, METAL("8f98ae"), 9, bevel=0, kind="metal")]
        for x, y, k, r in ((.02, .10, -.02, .17), (-.14, .16, -.22, .22), (.12, .20, -.40, .27), (-.03, .26, -.60, .33)): b.append(spare(place(ball(1, detail=1, color=fc), z+V((x, s*y, k)), (0, 0, k*90), (r*1.2, r, r*.8))))
    m["A3_Boat"] = fput(b); p = V((.62, .0, .33)); b = [tube([p, p+UP*2.45], [.075, .050], lit("6f503c", 1.5), 7), hoop(.066, .55, .09, 7, 0, SILVER, .02), tube([p+UP*2.30, p+V((.10, 0, 2.62)), p+V((.36, 0, 2.74)), p+V((.56, 0, 2.62)), p+V((.56, 0, 2.52))], [.050, .046, .042, .036, .030], METAL("4a4f62"), 6, "metal")]; place(b[1], (p.x, p.y, 0)); b.append(place(lantern(4.6, "frost", SILVER), p+V((.56, 0, 2.55))))
    for s in (-1, 1): b.append(tube([p+UP*2.2, side(.2, 1, s)], [.014, .014], ROPE[1], 3))
    m["B3_Boat"] = fput(b); return m
# ================================================================ Locked Mausoleum
TC = V((-.15, .45, 0)); TW, TH = 1.20, 1.36; PX, PY0, PY1, PW, PH = .60, -.80, -1.98, .43, 1.06          # the tomb: middle, half its width, its walls' height; the porch: middle, from, to, half its width, its walls' height
AP = V((.60, 1.60, 0)); KEY = V((-.66, -1.36, TOP)); SEX = V((-1.20, -1.36, TOP)); STAKES = ((-1.70, .87), (-1.70, -.72), (1.42, .02), (1.42, 1.74), (1.36, -1.74))
WALL = dict(c="a4abc0", low="757d95")
def slope(mb, T0, T1, B0, B1, rows, w, R, cols=TILES, lip=.045):
    """Slate tiles between an upper line T0-T1 and a lower line B0-B1, with a dark skin below them."""
    T0, T1, B0, B1 = map(V, (T0, T1, B0, B1)); n = (T1-T0 if (T1-T0).length > .05 else B1-B0).cross(B0-T0).normalized(); n = n if n.z > 0 else -n; out = ((B0+B1)/2-(T0+T1)/2)*V((1, 1, 0)); mb.face([p-n*.012 for p in (T0, T1, B1, B0)], mul(cols[2], .55), n)
    for r in range(rows):
        t0, t1 = r/rows, (r+1)/rows+.04; a0, a1, b0, b1 = T0.lerp(B0, t0), T1.lerp(B1, t0), T0.lerp(B0, t1), T1.lerp(B1, t1); l = (b1-b0).length; k = max(1, round(l/w)); U = [0]+[(i+(.5 if r % 2 else 0))/k for i in range(1, k)]+[1]
        for u, v in zip(U, U[1:]):
            g = .010/l; c = tone(R.choice(cols), .12, .8, R); h = .028+R.uniform(0, .014); d = R.uniform(-.01, .01); p = (a0.lerp(a1, u+g)+n*.004, a0.lerp(a1, v-g)+n*.004, b0.lerp(b1, v-g)+n*(h+d), b0.lerp(b1, u+g)+n*(h-d)); mb.face(p, [mul(c, .88)]*2+[mul(c, 1.22)]*2, n); mb.face((p[3], p[2], p[2]-UP*lip, p[3]-UP*lip), mul(c, 1.55), out)
def slit(w, h):
    """A narrow window with pale light, in a light frame, facing +Y, its foot at the origin."""
    g, m = MB(), MB(); A = arch(w, h, 2); B = [(x*1.65, z*1.12-.03) for x, z in A]; g.face([V((x, .02, z)) for x, z in A], "ice", (0, 1, 0))
    for i in range(len(A)): j = (i+1) % len(A); m.face([V((x, y, z)) for (x, z), y in ((A[i], .05), (A[j], .05), (B[j], .045), (B[i], .045))], mul(SLATEL, 1.1 if A[i][1]+A[j][1] > h*.7 else .95), (0, 1, 0)); m.face([V((x, y, z)) for (x, z), y in ((B[i], .045), (B[j], .045), (B[j], -.02), (B[i], -.02))], mul(SLATEL, .7), (B[i][0]+B[j][0], 0, B[i][1]+B[j][1]-h))
    return [g.obj("glow_frost"), m.obj()]
def bigkey():
    """A key as tall as a raven, standing on its beard: silver, a ring of three leaves to hold it by."""
    b = [tube([(0, 0, .0), (0, 0, .62)], [.050, .044], METAL(), 6, "metal"), tube([(0, 0, .52), (0, 0, .60)], [.075, .075], METAL("e3e9f4"), 6, "metal")]
    for x, z in ((-.125, .72), (.125, .72), (0, .92)): b.append(place(torus(.105, .036, color="d9dfea", seg=8, sides=3), (x, 0, z), (90, 0, 0)))
    return b
def chainring(rx, n=36):
    """A ring of chain that lies on the ground, seen only from above: flat links and links on edge in turn, 12 and 6 triangles."""
    mb = MB(); st = 2*math.pi/n; L = rx*st*.70
    for i in range(n):
        a = st*i; m = V((math.cos(a)*rx, math.sin(a)*rx, 0)); y = m.normalized(); x = V((-y.y, y.x, 0)); q = lambda u, v, z=0.0: m+x*(u*L)+y*v+UP*z
        if i % 2 == 0:
            O = [(-1, 0), (-.55, -.15), (.55, -.15), (1, 0), (.55, .15), (-.55, .15)]
            for j in range(6): p, e = O[j], O[(j+1) % 6]; mb.face((q(*p), q(*e), q(e[0]*.68, e[1]*.42, .05), q(p[0]*.68, p[1]*.42, .05)), mul("d5dbe8", 1.15 if p[1]+e[1] > 0 else .80), UP+y*(p[1]+e[1]))
        else:
            for k in (-1, 1): mb.face((q(-1, 0), q(1, 0), q(.6, .035*k, .13), q(-.6, .035*k, .13)), mul("aab2c6", 1.0 if k > 0 else .75), y*k+UP*.4)
            mb.face((q(-.6, -.035, .13), q(.6, -.035, .13), q(.6, .035, .13), q(-.6, .035, .13)), "eef2fa", UP)
    return mb.obj("metal", "ring")
def tomb():
    foot = dusk(pave("locked_mausoleum", seed=11, front=False, hide=lambda x, y: abs(x-TC.x) < 1.2 and abs(y-TC.y) < 1.2 or abs(x-PX) < .4 and -1.9 < y < -.7)); idle, fire = {}, {}; T, TI = 1.8, 3.2; R = random.Random(8); z0 = TOP+.12; q4 = lambda r, c=TC: [(c.x-r, c.y-r), (c.x+r, c.y-r), (c.x+r, c.y+r), (c.x-r, c.y+r)]
    # ---- a step all round, square walls of slate, the round end at the back, the porch with its door to the player
    b = [cbox((2*TW+.22, 2*TW+.22, .16), TC+UP*(TOP-.02), lambda p, n: mul(SLATE, 1.25 if n.z > .3 else .95), ch=.03), ring_wall(q4(TW), q4(TW-.05), z0, TH, 2, 1.0, 5, depth=.04, bevel=.022, lo=True, **WALL), lathe([(.76, TOP-.02), (.76, z0+.02), (0, z0+.02)], AP, lambda p, n: mul(SLATE, 1.25 if n.z > .3 else .95), 12, bevel=0), round_wall(.64, .62, z0, 1.06, 2, 5, 4, depth=.04, bevel=.02, lo=True, **WALL)]
    place(b[-1], AP); P4 = [(PX-PW, PY1), (PX+PW, PY1), (PX+PW, PY0+.1), (PX-PW, PY0+.1)]; b.append(ring_wall(P4, P4, TOP, PH, 2, .62, 6, depth=.035, bevel=.02, lo=True, **WALL)); f = MB()
    slope_ = lambda *a, **k: slope(f, *a, R=R, **k); E, H = TW+.17, .42; Z0, Z1 = TH-.02, 2.05          # the low hipped roof, a flat stone on its top
    for k in range(4): a, c = (V((*[(-1, -1), (1, -1), (1, 1), (-1, 1)][j % 4], 0)) for j in (k, k+1)); slope(f, TC+a*H+UP*Z1, TC+c*H+UP*Z1, TC+a*E+UP*Z0, TC+c*E+UP*Z0, 4, .35, R)
    for k in range(4): a = V((*[(-1, -1), (1, -1), (1, 1), (-1, 1)][k], 0)); b.append(rail(TC+a*H+UP*(Z1+.02), TC+a*(E+.02)+UP*(Z0+.02), .11, .09, SLATEL, seed=k))
    rf = [f.obj(name="tiles"), cbox((2*E-.02, 2*E-.02, .07), TC+UP*(Z0-.09), lambda p, n: mul(SLATEL, .95 if abs(n.z) < .5 else .6), ch=0), cbox((2*H+.16, 2*H+.16, .12), TC+UP*(Z1-.03), lambda p, n: mul(SLATEL, 1.15 if n.z > .3 else .9), ch=.03)]+b[-4:]; b = b[:-4]; f = MB()
    w, y0, y1, zr = PW+.14, PY1-.12, -.86, 1.62
    for s in (-1, 1): slope(f, (PX, y0, zr), (PX, y1, zr), (PX+s*w, y0, PH-.02), (PX+s*w, y1, PH-.02), 3, .28, R); b.append(rail((PX+s*(w+.02), y0-.02, PH-.05), (PX, y0-.02, zr+.03), .12, .11, SLATEL, up=(0, -1, 0), seed=s))
    b += [rail((PX, y0-.05, zr+.03), (PX, y1, zr+.03), .11, .09, SLATEL, seed=8), cprism([(-PW-.05, PH-.06), (PW+.05, PH-.06), (0, zr-.05)], .10, (PX, PY1-.01, 0), "b3b2cb"), f.obj(name="roof")]
    for i in range(10): a = 180*i/9.0; R_ = .80; a0, a1 = math.radians(18*i), math.radians(18*(i+1)); p, q = AP+V((math.cos(a0)*R_, math.sin(a0)*R_, 1.05)), AP+V((math.cos(a1)*R_, math.sin(a1)*R_, 1.05)); t = AP+V((0, -.25, 1.72)); f2 = MB(); c = tone(TILES[i % 4], .08, .6, R); m0, m1 = p.lerp(t, .48), q.lerp(t, .48); f2.face((p, q, m1, m0), [mul(c, 1.3)]*2+[mul(c, .8)]*2, UP); f2.face((m0+UP*.03, m1+UP*.03, t+UP*.02), [mul(c, 1.35)]*2+[mul(c, .8)], UP); f2.face((p, q, q-UP*.06, p-UP*.06), mul(SLATEL, .95), V((math.cos(a0), math.sin(a0), 0))); f2.face((p-UP*.06, q-UP*.06, AP+UP*.99), mul(SLATED, .8), -UP); b.append(f2.obj())
    # the sign in the gable: a keyhole full of pale light; the steps; two slits
    g = MB(); y = PY1-.066; g.face([V((PX+math.cos(a)*.095, y, 1.29+math.sin(a)*.095)) for a in (2*math.pi*j/9 for j in range(9))], "ice", (0, -1, 0)); g.face([V((PX+x, y, z)) for x, z in ((-.045, 1.24), (.045, 1.24), (.085, 1.05), (-.085, 1.05))], "ice", (0, -1, 0)); b.append(g.obj("glow_frost"))
    for i, (d, h) in enumerate(((.20, .20), (.40, .10))): b.append(cbox((1.02+.16*i, d, h), (PX, PY1-d/2-.0, TOP-.02), lambda p, n: mul(SLATEL, 1.1 if n.z > .3 else .8), ch=.02))
    for p, a in (((-1.02, TC.y-TW-.035, .55), 180), ((-.40, TC.y-TW-.035, .55), 180), ((TC.x-TW-.035, .55, .55), 90), ((TC.x+TW+.035, .95, .55), -90)): b += put(slit(.12, .42), p, (0, 0, a))
    for x, y in STAKES: b += [lathe([(.15, TOP-.02), (.13, TOP+.05), (0, TOP+.06)], (x, y, 0), METAL("7f879b"), 6, bevel=0, kind="metal")]
    # ---- chains over the roof as round a parcel, down two walls
    for a, b_ in ((270, 1), (180, 1), (0, 0), (90, 0)):
        d = hx(1, a); rf.append(chain(TC+d*(H+.05)+UP*(Z1+.10), TC+d*(E+.02)+UP*(Z0+.09), -.03, .40, .23, .046))
        if b_: rf.append(chain(TC+d*(H+.02)+UP*(Z1+.135), TC-d*(H+.02)+UP*(Z1+.135), 0, .40, .23, .046))
        if b_: b.append(chain(TC+d*(E+.05)+UP*(Z0+.02), TC+d*(TW+.13)+UP*(z0+.05), 0, .40, .23, .046, up=d))
    # ---- the place of the great key: a round stone with a silver plate
    b += [lathe([(.30, TOP-.02), (.30, TOP+.16), (.25, TOP+.21), (0, TOP+.21)], (KEY.x, KEY.y, 0), lambda p, n: mul(SLATEL, 1.1 if n.z > .3 else .85), 10, bevel=0), lathe([(.17, TOP+.20), (.16, TOP+.235), (0, TOP+.235)], (KEY.x, KEY.y, 0), METAL(), 10, bevel=0, kind="metal")]
    base = strip_down(part(b, "Base"), -.93); RP = TC+UP*Z0; roof = strip_down(part(rf, "Roof", RP, base), -.93); F = TC+V((TW-.1, TW-.1, Z0+.1)); pn, k_ = pennant(F+UP*1.05, .62, .25, 3, roof, T=TI, c=VIOLET, trim=SILVER, ang=-15); idle.update(k_); parent(part([tube([F, F+UP*1.18], [.028, .020], METAL(), 5, "metal")], "Staff", F), roof)
    # ---- the doors, and what hangs on them: far more than they need
    dr = [cbox((.30, .07, .80), (PX+s*.155, PY1-.04, TOP+.16), lambda p, n, s=s: mul("5b4a63", 1.2 if s < 0 else 1.0), ch=.015) for s in (-1, 1)]+[cbox((.74, .06, .10), (PX, PY1-.09, z), METAL("7f879b"), ch=0, kind="metal") for z in (.42, .78)]; g = MB(); g.face([V((PX+x, PY1-.077, z)) for x, z in ((-.012, .30), (.012, .30), (.012, 1.06), (-.012, 1.06))], "ice", (0, -1, 0)); doors = part(dr+[g.obj("glow_frost")], "Doors", (PX, PY1, .6), base); lk = []; lr = []
    for x, z, k, c, r in ((0, .60, .30, "d5dbe8", 0), (-.24, .44, .20, "8f98ae", 9), (.23, .46, .22, "c79a5a", -8), (-.22, .80, .19, "c79a5a", -6), (.21, .82, .18, "d5dbe8", 11)): lk += put(put(padlock(k, c), rot=(0, r, 0)), (PX+x, PY1-.17, z), (0, 0, 180))
    tilt = math.degrees(math.atan2(Z1-Z0, E-H)); mid = TC+V((0, -(E+H)/2, (Z0+Z1)/2)); nn = V((0, -math.sin(math.radians(tilt)), math.cos(math.radians(tilt))))
    for x, u, k, c in ((0, .02, .60, "d5dbe8"), (-.64, -.22, .36, "c79a5a"), (.60, -.20, .30, "8f98ae")): lr += put(put(padlock(k, c, "7f879b" if k > .5 else None), rot=(90-tilt, 0, 180)), mid+V((x, 0, 0))+V((0, math.cos(math.radians(tilt)), math.sin(math.radians(tilt))))*u+nn*k*.30)
    lk += put(padlock(.34, "8f98ae"), (TC.x, TC.y-TW-.17, .62), (0, 0, 180))+put(padlock(.40, "d5dbe8"), (TC.x-TW-.18, TC.y, .72), (0, 0, 90))
    locks = part(lk, "Locks", (PX*.4+TC.x*.6, TC.y-.3, .75), base); high = part(lr, "LocksRoof", TC+UP*1.0, roof); ch = []
    for (x, y), w_ in zip(STAKES, ((TC.x-TW-.03, .72), (TC.x-TW-.03, -.40), (TC.x+TW+.03, .10), (TC.x+TW+.03, 1.45), (PX+PW+.03, -1.55))): ch.append(chain((*w_, .92), (x, y, TOP+.13), .10, .25, .17, .036))
    out = part(ch, "ChainsOut", (0, 0, TOP), base)
    # the great chain that shuts the ground: at rest as small as a pea inside the tomb, in 'fire' it leaps out, lies round everything and is locked in front
    RC = V((0, -.12, TOP)); shut = part([place(chainring(2.72), RC+UP*.03)]+put(padlock(.66, "f0cf6a", "8f98ae"), RC+V((0, -2.80, .20)), (58, 0, 180)), "ChainRing", RC, base); shut.data.transform(Matrix.Diagonal((.01, .01, .01, 1)))
    # ---- the sexton and his key
    rv = raven("8f4a6c"); me = lambda L, o=(0, 0, 0): put(put(L, o), SEX, (0, 0, -90), MK*.95); wp = lambda p: SEX+Matrix.Rotation(math.radians(-90), 3, "Z") @ (V(p)*MK*.95)
    ring_ = [place(torus(.14, .018, color=SILVER, seg=7, sides=3), (-.20, -.10, .30), (0, 90, 0))]+[tube([(-.20, -.10+.14*math.cos(a), .30+.14*math.sin(a)), (-.225, -.10+.24*math.cos(a), .24+.20*math.sin(a))], [.012, .026], METAL("e3e9f4"), 3, "metal") for a in (3.7, 4.6, 5.5)]
    man = part(me(rv["body"]+ring_), "Sexton", SEX, base); cap = [lathe([(.150, -.01), (.155, .02), (.120, .075), (.03, .11), (0, .10)], color=lambda p, n: mul("4a4f6b", 1.5 if n.z > .5 else 1), sides=9, bevel=0), ball(.035, (0, 0, .115), VIOLET, detail=1)]
    hd = part(me(rv["head"]+put(cap, (0, -.02, .165), (-6, 6, 0)), RN), "SextonHead", wp(RN), man); ARMS = []
    for s, h in ((-1, (.10, .26, .11)), (1, (-.10, .26, .11))): o = V((s*RS.x, 0, RS.z)); ARMS.append(part(me(rv["arm"](s, (s*.02, .13, .0), h), o), "SextonArm"+("L" if s < 0 else "R"), wp(o), man))
    key = part(put(bigkey(), KEY+UP*.22, (0, 0, 14), 1.25), "Key", KEY, base); empty("Muzzle", TC+UP*.2, base)
    # ---- how it moves
    si = lambda t, a, p=0, n=1: a*math.sin(2*math.pi*n*t/TI+p); idle[hd] = {"rot": sweep(lambda t: (si(t, 3), 0, si(t, 13, 1)-5), TI, 16)}; idle[man] = {"rot": sweep(lambda t: (0, si(t, 1.5), 0), TI, 16)}; idle[doors] = {"loc": sweep(lambda t: (0, -.018*max(0, math.sin(2*math.pi*3*t/TI))**8 if t < TI*.55 else 0, 0), TI, 48)}
    kr = lambda t: -16*ease(0, .14, t)+196*ease(.14, .50, t); S = [i/30 for i in range(55)]; hit = lambda t, a, d=9: math.exp(-(t-a)*d)*math.cos((t-a)*42) if t >= a else 0
    fire[key] = {"rot": [(t, (0, 0, kr(t))) for t in S], "loc": [(t, (0, 0, -.06*ease(.42, .50, t)*(1-ease(1.2, 1.6, t)))) for t in S]}; lean = lambda t: ease(.05, .30, t)*(1-ease(.55, .85, t))
    fire[man] = {"rot": [(t, (0, 9*lean(t)-3*hit(t, .5), 10*math.sin(math.pi*ease(.14, .50, t)))) for t in S]}; fire[hd] = {"rot": [(t, (0, 5*lean(t), -5+58*ease(.86, 1.0, t)*(1-ease(1.35, 1.7, t))+13*math.sin(1)*(1-ease(0, .1, t)+ease(1.6, 1.8, t)))) for t in S]}
    for o, s in zip(ARMS, (-1, 1)): fire[o] = {"rot": [(t, (0, 0, s*-20*math.sin(math.pi*ease(.14, .50, t)))) for t in S]}
    fire[locks] = {"scale": [(t, 1+.10*ease(.18, .42, t)*(1-ease(.43, .50, t))+.022*hit(t, .5)) for t in S]}; fire[high] = {"scale": [(t, 1+.20*ease(.18, .42, t)*(1-ease(.43, .50, t))+.03*hit(t, .5)) for t in S]}; fire[out] = {"scale": [(t, (1, 1, 1-.25*ease(.2, .42, t)*(1-ease(.43, .50, t))+.30*ease(.43, .50, t)*(1-ease(1.35, 1.7, t))+.18*hit(t, .5, 6))) for t in S], "rot": [(t, (0, 0, 1.6*hit(t, .5, 5))) for t in S]}
    fire[doors] = {"loc": [(t, (0, -.055*max(0, hit(t, .84, 14))-.075*max(0, hit(t, 1.04, 14)), 0)) for t in S]}          # something inside knocks, twice: doors and roof jump, the chains hold
    kn = lambda t, a: math.sin(math.pi*min(1, max(0, (t-a)/.17))); hop = {"loc": [(t, (0, 0, .15*kn(t, .84)+.20*kn(t, 1.06)-.02*max(0, hit(t, .5)))) for t in S], "rot": [(t, (-3.5*kn(t, .84)+2*kn(t, 1.06), 3*kn(t, .84)-5*kn(t, 1.06), 0)) for t in S]}; fire[roof] = hop
    out_ = lambda t: 0 if t < .30 else (.25+.83*ease(.30, .46, t)-.08*ease(.46, .52, t)+.012*hit(t, .52, 7))*(1-.72*ease(1.34, 1.66, t)); seen = lambda t: .32 < t < 1.62          # it lies there while something knocks, then it slides back
    fire[shut] = {"scale": [(t, 100*out_(t) if seen(t) else 1) for t in S], "rot": [(t, (0, 0, -70*(1-ease(.30, .50, t))+50*ease(1.34, 1.66, t))) for t in S], "loc": [(t, (0, 0, .50*math.sin(math.pi*ease(.30, .52, t)) if seen(t) else 0)) for t in S]}
    # ---- level 2: silver on the ridges, four stone urns with pale flames, violet cloths. Level 3: a stone raven on the top with a key in his beak, gold on the porch
    L2 = []; U2 = []
    for k in range(4):
        a = V((*[(-1, -1), (1, -1), (1, 1), (-1, 1)][k], 0)); p = TC+a*(E-.12)+UP*(Z0-.03)
        if k != 2: U2 += [cbox((.24, .24, .20), p, lambda q, n: mul(SLATEL, 1.1 if n.z > .3 else .9), ch=0), lathe([(.07, .20), (.15, .30), (.14, .38), (.10, .37), (0, .36)], p, lambda q, n: mul(SLATEL, 1.0), 8, bevel=0), place(EP.flame((0, 0, 0), UP, .095, .34, .22, "glow_frost", 6, k), p+UP*.36)]
        U2.append(rail(TC+a*(H+.05)+UP*(Z1+.075), TC+a*(E-.26)+UP*(Z0+.17), .055, .035, "e3e9f4", seed=k))
    L2 += [place(flag(.46, .62), (x, TC.y-TW-.045, TH-.14), (0, 0, 180)) for x in (-.72,)]+[place(flag(.50, .60), (TC.x-TW-.045, y, TH-.14), (0, 0, 90)) for y in (-.12, 1.12)]
    L2 += [place(finial(0, 1.0, SILVER), (PX, y0-.02, zr+.06))]; lv = part(L2, "Lv2", (0, 0, 0), base); fire[part(U2, "Urns", RP, lv)] = hop; z = Z1+.09
    st = fuse([ball(.30, (0, -.04, .40), squash=(.92, 1.05, 1.25)), ball(.21, (0, .10, .80)), tube([(0, .24, .82), (0, .44, .77), (0, .58, .64)], [.11, .075, .02]), tube([(0, -.25, .34), (0, -.62, .12)], [.17, .06]), ball(.13, (-.13, .06, .10)), ball(.13, (.13, .06, .10))]+[tube([(s*.25, .05, .62), (s*.31, -.12, .38), (s*.16, -.46, .20)], [.10, .11, .04]) for s in (-1, 1)], .045, gstone("a9b0c4"), 340, 2); L3 = [st]+[ball(.040, (s*.155, .235, .85), detail=1, kind="glow_frost") for s in (-1, 1)]
    L3 += put(bigkey(), (.38, .50, .66), (0, -90, 0), .62); L3 = put(L3, TC+UP*z, (0, 0, 150), 1.12)+[cbox((.92, .92, .07), TC+UP*(z-.01), METAL("d5dbe8"), ch=.015, kind="metal")]; bird = part(L3, "StoneRaven", RP); L3 = []; fire[bird] = hop
    for s in (-1, 1): L3 += [tube([(PX+s*(PW+.02), PY1-.10, TOP+.18), (PX+s*(PW+.02), PY1-.10, PH-.06)], [.085, .070], lit(SLATEL, 1.1, .9), 8), cbox((.24, .22, .09), (PX+s*(PW+.02), PY1-.10, PH-.10), METAL("d5dbe8"), ch=0, kind="metal")]
    l3 = part(L3, "Lv3", (0, 0, 0), lv); parent(bird, l3); clip("idle", TI, idle, loop=True); clip("fire", T, fire); shade_big(reach=.7, ao=.42)
    print("NOTE locked_mausoleum", tris(), "triangles; Foot", count_(foot), "Lv2+3", count_(lv), "Locks", count_(locks), "Base", count_(bpy.data.objects["Base"])-count_(lv)); export("towers", "locked_mausoleum")
def tomb_trim(T_):
    m = {}; dark = lambda p, n: mul("4a4f62", 1.7 if n.z > .6 else 1.1 if n.z > 0 else .7); E, Z0, Z1 = TW+.17, TH-.02, 2.05
    # A1: iron balls on the chains. B1: silver stakes and a second chain from the eaves
    m["A1"] = [o for x, y in STAKES for o in (place(ball(.215, detail=2, color=dark, kind="metal"), (x, y, TOP+.20)), place(torus(.16, .030, color=SILVER, seg=9, sides=3), (x, y, TOP+.33)))]; b = []
    for (x, y), w in zip(STAKES, ((TC.x-E+.05, .87), (TC.x-E+.05, -.60), (TC.x+E-.05, .02), (TC.x+E-.05, 1.6), (PX+.5, -1.74))): b += [lathe([(.17, TOP), (.14, TOP+.10), (.075, TOP+.16), (.060, TOP+1.02), (.115, TOP+1.06), (.115, TOP+1.13), (0, TOP+1.42)], (x, y, 0), METAL("d5dbe8"), 6, bevel=0, kind="metal"), chain((*w, Z0+.05 if abs(w[0]-PX) > .6 else PH), (x, y, TOP+1.0), .10, .22, .15, .032)]
    m["B1"] = b
    # A2: pale candles on the steps of the porch and in rows along the eaves, where one sees them. B2: a wreath of black and violet feathers that lies on the roof round the top stone, a silver bow
    R = random.Random(2); rz = lambda p: Z1-max(0, max(abs(p.x-TC.x), abs(p.y-TC.y))-.42)*(Z1-Z0)/(E-.42)
    def candle(p, h, k=1.0): return [tube([p-UP*.03, p+UP*h], [.050*k, .042*k], lambda q, n: mul("ece7f3", 1.0 if n.z > -.3 else .7), 5), lathe([(0, 0), (.044*k, .055*k), (0, .19*k)], p+UP*(h+.01), "ice", 4, bevel=0, kind="glow_frost")]
    m["A2"] = [o for s in (-1, 1) for k in (0, 1, 2) for o in candle(V((PX+s*(.44+.10*k), PY1-.12-.17*k, TOP+(.18 if k == 0 else .08))), R.uniform(.13, .30), .85)]
    at = [V((TC.x+x, TC.y-E+.13, 0)) for x in (-1.0, -.76, -.52, -.28, .13)]+[V((TC.x+s*(E-.13), TC.y+y, 0)) for s in (-1, 1) for y in (-.88, -.60, -.32, .30, .60, .90)]; m["A2_Roof"] = [o for p in at for o in candle(p+UP*(rz(p)+.05), R.uniform(.12, .28))]
    b = []; r = .72; c = TC+UP*Z1
    for i in range(30):
        a = 360/30*i; d = hx(1, a); y = V((-d.y, d.x, 0)); p, e = c+d*(r-.12), c+d*(r+.30+.08*(i % 2))+y*.24; p.z = rz(p)+.13; e.z = rz(e)+.09+.05*(i % 2); b.append(plume(p, e, .115, "3d4364" if i % 2 else "7d57bd", "b9c1da" if i % 2 else "cbb6ee"))
    g = [V((c.x, c.y, 0))+hx(r-.06, 15*i) for i in range(25)]; b.append(tube([V((p.x, p.y, rz(p)+.13)) for p in g], [.075]*25, "33364c", 5)); q = c+V((.0, -.60, .14))
    for s in (-1, 1): b += [place(cprism([(0, -.04), (s*.26, -.15), (s*.30, .13), (0, .05)][::s], .06, (0, 0, 0), METAL("e3e9f4"), kind="metal"), q, (-50, 0, 0), 1.35), place(cprism([(0, 0), (s*.10, -.36), (s*.22, -.30), (s*.05, .02)][::-s], .035, (0, 0, 0), METAL("d5dbe8"), kind="metal"), q, (-56, 0, 0), 1.2)]
    b.append(ball(.10, q+UP*.03, METAL("f0f4fb"), detail=1, kind="metal")); m["B2_Roof"] = b
    # A3: one gigantic lock over the porch. B3: a second raven on the porch roof with a lantern
    q = V((PX, -1.36, 1.50)); b = put(padlock(1.0, "d5dbe8", "8f98ae"), q+UP*.34, (0, 0, 180)); b += [cbox((1.14, .60, .10), q+UP*(-.14), METAL("8f98ae"), ch=.02, kind="metal")]+[chain(q+V((s*.52, 0, .30)), (PX+s*(PW+.17), -1.36, PH+.06), 0, .22, .16, .034) for s in (-1, 1)]; m["A3"] = b
    rv = raven(VIOLET); p = V((PX, -1.45, 1.66)); k = MK*.92; tm = lambda L, o=(0, 0, 0): put(put(L, o), p, (0, 0, 205), k); b = tm(rv["body"])+tm(rv["head"]+put(tophat(1.05), (0, -.01, .175), (-7, -6, 0)), RN)
    for s, e, h in ((1, (.10, .10, .06), (.16, .22, .20)), (-1, (-.07, .06, -.12), (-.05, .16, -.10))): b += tm(rv["arm"](s, e, h), V((s*RS.x, 0, RS.z)))
    lp = p+Matrix.Rotation(math.radians(205), 3, "Z") @ (V((RS.x+.18, .37, RS.z+.24))*k); m["B3"] = b+[place(lantern(3.0, "frost", SILVER), lp), cbox((.34, .34, .10), (PX, -1.45, 1.60), lambda p_, n: mul(SLATEL, 1.0), ch=0)]; return m
def proj():
    """He himself in flight, along +Y, his wings wide open, claws first."""
    b = put(gbody(False, 300), rot=(-38, 0, 0))+put(horned(170), Matrix.Rotation(math.radians(-38), 3, "X") @ NECK, (-8, 0, 0))
    for s in (-1, 1): b += put(put(gwing(s), rot=(0, 0, 0)), Matrix.Rotation(math.radians(-38), 3, "X") @ BACK(s), (-50, s*52, 0), 1.25)
    join(put(b, (0, -.1, -.35), k=GK), "Gargoyle"); shade_scene(ao=.3, ground=False); export("towers", "proj_gargoyle")
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), ["gargoyle_ledge", "proj"])
    for n in only: RND.seed(7); reset(); dict(gargoyle_ledge=ledge, black_ferry=ferry, locked_mausoleum=tomb, proj=proj)[n]()
