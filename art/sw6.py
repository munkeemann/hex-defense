"""Three towers of the Ravenfolk: the Toll House, the Hiring Hall, the Old Raven; and the raven in a coat they share.
    python art/build.py sw6.py [--only=toll_house,toll_coin,hiring_hall,old_raven,raven_flight,iron_feather] [--see] [--see=1,3,f.35]      builds; --see = pictures of levels and moments (art/shots/sw6_<name>_<view>.png)
    python art/build.py trim_a.py --only=toll_house --check        its six upgrade parts (<name>_trim below)
Black wears dark slate, black feathers, tarnished silver, pale lantern light and a little violet; light edges everywhere, or it is mush at the size of the game."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big, hexes, cpu
from spear import smooth, rail, lit, put, rot, count
import units as U, shapes, footing
SLATES = ("55607a", "485270", "64708c", "4d5272"); WOOD, WOODD, WOODL = "6a5348", "4a3a38", "93786a"; SILVER, SILVERD = "ccd2dc", "8f97a6"; PLASTER = "b8b2c0"; VIOLET, VIOLETD, VIOLETL = "6b4a96", "473069", "9a7cc8"
FEATHER, SHEEN = "2d2c3c", "6a7199"; BEAK = "8f8a9e"; TI = 3.6
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
plume = lambda p, n: mix(FEATHER, SHEEN, max(0, min(1, .15+.75*n.z)))
silver = lambda p, n: mul(SILVER, 1.12 if n.z > .3 else .92 if n.z > -.3 else .7)
def slate_foot(shape, keep=None, **k):
    """pave() in the colours of the Ravenfolk: slate kerb, violet stones with a silver arrow (keep(x, y) = on which of the hexagons that look out)."""
    old = footing.looks_out; footing.looks_out = lambda s: [j for j in old(s) if not keep or keep(*footing.rim(s)[j][0])]; o = pave(shape, **k); footing.looks_out = old; la = o.data.color_attributes["Col"].data
    for p in o.data.polygons:
        metal = o.data.materials[p.material_index].name.startswith("metal")
        for i in p.loop_indices:
            c = la[i].color; r, g, b = c[0], c[1], c[2]; l = .35*r+.5*g+.15*b
            if metal: q = mul(SILVER, 1.0)
            elif b > 1.6*r: q = mul(VIOLET, .8+l*1.2)
            elif g > 1.12*r: q = (r*.72, g*.78, b*.95)
            else: q = mul("8b90a8", .22+1.04*l)
            la[i].color = (*q[:3], 1)
    return o
def turns(o, yaw, K, length, step=2):
    """Keys for a joint told in the frame of a figure that looks to yaw+90 degrees."""
    Q = rot(yaw, "Z"); out = []; last = None; n = round(length*FPS)
    for f in list(range(0, n, step))+[n]:
        e = smooth(K, f/FPS); M = Q @ Euler([math.radians(a) for a in e]).to_matrix() @ Q.transposed(); last = M.to_euler("XYZ", last) if last else M.to_euler("XYZ"); out.append((f/FPS, [math.degrees(a) for a in last]))
    return out
def shifts(yaw, K, length, step=2):
    Q = rot(yaw, "Z"); n = round(length*FPS); return [(f/FPS, Q @ V(smooth(K, f/FPS))) for f in list(range(0, n, step))+[n]]
def crook(L, f):
    for o in L:
        for v in o.data.vertices: v.co = f(v.co.copy())
    return L
def disc(r, th=.02, c=SILVER, sides=10, kind="vc", mark=True, field=None):
    """A coin that stands, its faces to +Y and -Y: a raised rim and a beak pressed into it."""
    b = [aim(lathe([(r*.9, 0), (r, th*.25), (r, th*.75), (r*.9, th)], color=lambda p, n: mul(c, .92 if abs(n.z) > .95 else 1.2 if n.z > -.2 else .6), sides=sides, bevel=0, kind=kind), (0, -th/2, 0), (0, 1, 0))]
    if mark:
        mb = MB()
        if field:
            for s in (1, -1): mb.face([V((math.cos(2*math.pi*i/sides)*r*.78, s*(th/2+.004), math.sin(2*math.pi*i/sides)*r*.78)) for i in range(sides)], field, (0, s, 0))
        for s in (1, -1): mb.face([V((x*r, s*(th/2+.008), z*r)) for x, z in ((-.5, .28), (-.1, .5), (.25, .38), (.72, -.05), (.18, .02), (-.05, -.5), (-.42, -.2))], mul(c, 1.15 if field else .45), (0, s, 0))
        b.append(mb.obj(kind))
    return join(b, "disc")
def coins(at, r, h, n=8, seed=1, c=SILVER, big=.040):
    """A heap of silver: a low cone with single coins on it."""
    R = random.Random(seed); b = [lathe([(r, 0), (r*.72, h*.5), (r*.3, h*.92), (0, h)], color=lambda p, m: mul("6d7488", R.uniform(.8, 1.2)), sides=9, bevel=0)]
    for i in range(n): a, q = R.uniform(0, 360), R.uniform(.25, .95); b.append(place(lathe([(big, 0), (big, .014)], color=lambda p, m, q=R.uniform(.92, 1.2): mul(c, q if m.z > .5 else .55), sides=6, bevel=0), hx(r*q, a, h*(1-q)*.95+.004), (R.uniform(-28, 28), R.uniform(-28, 28), a)))
    return put(b, at)
def chest(w, d, h, at, ang=0, seed=1, open_=0, c=WOOD):
    """A strongbox with iron bands and a round lid; open_ = coins look out."""
    k = h*.55; lid = [(-d/2, 0), (d/2, 0), (d/2*.92, h*.22), (d*.28, h*.42), (-d*.28, h*.42), (-d/2*.92, h*.22)]
    b = [cbox((w, d, k), (0, 0, 0), mul(c, 1.05), ch=.012)]; L = [place(cprism(lid, w+.01, color=lambda p, n: mul(c, 1.35 if n.z > .4 else .95)), rot=(0, 0, 90))]
    for x in (-w*.32, w*.32): b.append(cbox((.045, d+.02, k), (x, 0, 0), "iron", ch=.006, kind="metal")); L.append(place(cprism([(y*1.05, z*1.06) for y, z in lid], .045, color="iron", kind="metal"), (x, 0, 0), (0, 0, 90)))
    L.append(cbox((.07, .03, .09), (0, -d/2-.008, -.04), SILVER, ch=.006, kind="metal"))
    if open_: b += coins((0, 0, k*.92), min(w, d)*.44, .09, 6, seed)
    b += put(put(L, (0, -d/2 if open_ else 0, 0)), (0, d/2 if open_ else 0, k), (-open_, 0, 0)) if open_ else put(L, (0, 0, k)); return put(b, at, (0, 0, ang))
# ================================================================ a raven in a coat
def raven_parts(coat=VIOLET, vest="8d8a9c", hat="tricorn", hands=((-.22, .10, .30), (.22, .12, .30)), sit=0.0, hold=None, scarf=None, hatc="33324a", trim=SILVER):
    """{Body, Legs, Skull, ArmL, ArmR} and their joints, facing +Y, feet at z=0, about .86 high. sit = height of the seat. hold(side) = things in a hand, made with the hand at the origin."""
    HP = sit+.02 if sit else .27; J = dict(Body=V((0, 0, HP)), Legs=V((0, 0, HP)), Skull=V((0, .01, HP+.36)), ArmL=V((-.125, 0, HP+.27)), ArmR=V((.125, 0, HP+.27))); P = {}; N = 10; mb = MB()
    G = [[V((math.cos(2*math.pi*(i+.5)/N)*rx, math.sin(2*math.pi*(i+.5)/N)*ry, HP+z)) for i in range(N)] for z, rx, ry in ((-.13 if not sit else -.03, .185, .165), (0, .150, .135), (.11, .118, .100), (.24, .152, .112), (.33, .090, .080))]
    for j in range(4):
        for i in range(N):
            q = (i+1) % N; front = i in (1, 2, 3) if j else i == 2; c = vest if front and i == 2 else trim if front and j == 3 else coat; mb.face((G[j][i], G[j][q], G[j+1][q], G[j+1][i]), mul(c, (.84+.10*j)*(1.10 if i % 2 else .92)), G[j][i]+G[j][q]-UP*2*G[j][i].z)
    b = [spare(mb.obj())]; b += [cbox((.022, .016, .022), (0, y, HP+z), SILVER, ch=0, kind="metal") for z, y in ((.06, .118), (.13, .102), (.20, .112))]
    mb = MB()          # a stiff collar that stands up behind the head, two coat tails, black feathers between them
    for s in (-1, 1): mb.face([V(p) for p in ((s*.03, .095, HP+.27), (s*.125, .055, HP+.29), (s*.155, .02, HP+.43), (s*.075, .085, HP+.35))], mul(coat, 1.45), (s, .6, .4)); mb.face([V(p) for p in ((s*.125, .055, HP+.29), (s*.09, -.09, HP+.30), (s*.10, -.12, HP+.45), (s*.155, .02, HP+.43))], mul(coat, 1.25), (s, -.4, .4)); mb.face([V(p)*1 for p in ((s*.125, .05, HP+.29), (s*.09, -.085, HP+.30), (s*.10, -.115, HP+.45), (s*.15, .02, HP+.43))], mul(coat, .7), (-s, .4, 0))
    t = -.02 if sit else -.10
    for s in (-1, 1): A = [V((s*.01, -.13, HP+.06)), V((s*.12, -.12, HP+.05)), V((s*.14, -.24, HP+t-.06)), V((s*.05, -.26, HP+t-.12))]; mb.face(A, [mul(coat, .95), mul(coat, .95), mul(coat, 1.2), mul(coat, 1.2)], (0, -1, .6)); mb.face([p+V((0, .012, -.012)) for p in A], mul(coat, .6), (0, 1, -.6))
    for x, w, l in ((0, .045, .20), (-.05, .035, .16), (.05, .035, .16)): A = [V((x-w, -.14, HP+.02)), V((x+w, -.14, HP+.02)), V((x*1.7+w*.8, -.16-l, HP+t-.02)), V((x*1.8, -.20-l, HP+t-.04)), V((x*1.7-w*.8, -.16-l, HP+t-.02))]; mb.face(A, plume(0, V((0, 0, .6))), (0, 0, 1)); mb.face([p-UP*.014 for p in A], FEATHER, (0, 0, -1))
    b.append(mb.obj()); P["Body"] = b
    if scarf: b.append(place(torus(.092, .034, color=scarf, seg=9, sides=5, kind="vc"), (0, .01, HP+.335), scale=(1, 1, .9)))
    b = []
    for s in (-1, 1):
        kn = V((s*.075, .20, HP-.01)) if sit else V((s*.065, .045, HP-.12)); ft = V((s*.075, .235, .03)) if sit else V((s*.075, .01, .03)); b.append(tube([(s*.06, .02, HP), kn, ft], [.055, .036, .020], lambda p, n, z=ft.z+.06: col("7d7488") if p.z < z else plume(p, n), 5))
        for a in (-32, 0, 32): b.append(tube([ft, ft+V((math.sin(math.radians(a+s*8))*.10, math.cos(math.radians(a))*.10, -.018))], [.020, .008], "8d8496", 4))
    P["Legs"] = b; z = HP+.44; b = [ball(.112, (0, .005, z), plume, (.95, 1.08, 1.0), 1), tube([(0, 0, z-.10), (0, .005, z)], [.075, .085], plume, 7)]
    B = [V((0, .07, z+.060)), V((-.058, .075, z)), V((0, .075, z-.050)), V((.058, .075, z))]; M = [V((0, .225, z+.040)), V((-.036, .215, z-.006)), V((0, .205, z-.040)), V((.036, .215, z-.006))]; T = V((0, .335, z-.080)); mb = MB()
    for i in range(4): j = (i+1) % 4; m = (B[i]+B[j])/2-V((0, .07, z)); cc = mul(BEAK, 1.32 if m.z > 0 else .72); mb.face((B[i], B[j], M[j], M[i]), cc, m); mb.face((M[i], M[j], T), cc, m)
    for s in (-1, 1): e = V((s*.082, .078, z+.028)); n = V((s*.8, .6, .1)).normalized(); t_ = V((-n.y, n.x, 0))*.030; mb.face((e-t_-UP*.020, e+t_-UP*.020, e+t_+UP*.016, e-t_+UP*.016), "eef6fa", n); f = e+n*.004+V((0, .006, 0)); mb.face((f-t_*.35-UP*.016, f+t_*.35-UP*.016, f+t_*.35+UP*.014, f-t_*.35+UP*.014), "17151f", n); b.append(cbox((.070, .030, .024), (s*.074, .092, z+.040), "3a3a50", (0, s*-22, s*-38), ch=0))          # a heavy brow: he is not amused
    b.append(mb.obj()); b += [aim(cone(.040, .13, (0, 0, 0), plume, 4, bevel=0), p, d) for p, d in (((0, -.085, z+.02), (0, -1, .15)), ((.03, -.075, z-.05), (.25, -1, -.35)), ((-.035, -.075, z-.045), (-.25, -1, -.3)))]
    if hat == "tricorn":
        mb = MB(); C = V((0, -.045, z+.085)); R3 = [hx(.185 if i % 2 == 0 else .120, 90+60*i)+UP*(.030 if i % 2 == 0 else .080) for i in range(6)]; I = [hx(.095, 90+60*i) for i in range(6)]
        for i in range(6): j = (i+1) % 6; mb.face((C+I[i], C+I[j], C+R3[j], C+R3[i]), mul(hatc, 1.25), (0, 0, 1)); mb.face((C+I[i]-UP*.012, C+I[j]-UP*.012, C+R3[j]-UP*.012, C+R3[i]-UP*.012), mul(hatc, .6), (0, 0, -1)); b.append(tube([C+R3[i], C+R3[j]], [.008, .008], trim, 3, "metal"))
        b += [mb.obj(), lathe([(.100, 0), (.092, .06), (.055, .10), (0, .11)], C-UP*.008, lit(hatc, 1.7, 1.1), 8, bevel=0)]
    elif hat == "tall":          # a felt hat with a dent, its brim turned down over one eye
        C = V((0, -.015, z+.082)); b += put([lathe([(.175, -.012), (.180, .002), (.095, .018), (.090, .02)], color=lit(hatc, 1.6, .8), sides=10, bevel=0), tube([(0, 0, 0), (0, -.005, .10), (.01, -.03, .19), (.03, -.07, .235)], [.098, .088, .070, .034], lit(hatc, 1.7, 1.1), 8), tube([(0, 0, .015), (0, 0, .045)], [.103, .099], scarf or VIOLETL, 8)], C, (9, 7, 0))
    elif hat == "hood": b += [lathe([(.100, -.13), (.140, -.06), (.140, .05), (.100, .12), (.03, .16), (0, .165)], (0, -.035, z), lit(hatc, 1.7, .9), 8, bevel=0), aim(cone(.06, .15, (0, 0, 0), lit(hatc, 1.7, .9), 5, bevel=0), (0, -.09, z+.10), (0, -1, .1))]
    elif hat == "plume": b += [lathe([(.170, -.004), (.172, .008), (.095, .022)], (0, -.01, z+.08), lit(hatc, 1.6, .8), 10, bevel=0), lathe([(.098, 0), (.100, .05), (.075, .095), (0, .105)], (0, -.01, z+.085), lit(hatc, 1.7, 1.1), 8, bevel=0), tube([(.09, -.02, z+.12), (.15, -.09, z+.20), (.15, -.21, z+.21), (.12, -.29, z+.13)], [.018, .038, .034, .006], lit(scarf or VIOLETL, 1.3, .9), 4)]
    P["Skull"] = [crook([o], lambda v, c=V((0, 0, z-.08)): c+rot(14, "X") @ (v-c))[0] for o in b]
    for i, (n, s) in enumerate((("ArmL", -1), ("ArmR", 1))):
        S, H = J[n], V(hands[i])+V((0, 0, HP-.27)); d = H-S; el = S+d*.5+V((s*.06, -.045, -.05)); b = [tube([S+V((-s*.02, 0, .01)), el, S.lerp(H, .88)], [.062, .052, .046], lit(coat, 1.35, .92), 6), tube([S.lerp(H, .80), S.lerp(H, .92)], [.062, .060], trim if trim != SILVER else mul(coat, 1.6), 6)]; e = (H-el).normalized(); q = S.lerp(H, .9); w = e.cross(UP).normalized()
        b += [aim(cone(.022, .10, (0, 0, 0), plume, 4, bevel=0), q, e+w*k) for k in (-.42, 0, .42)]
        if hold: b += put(hold(s) or [], H)
        P[n] = b
    return P, J
def raven(name, at, ang, par, k=1.0, **q):
    """Builds him and hangs him on par: name (the root, at his hip) > nameLegs, nameSkull, nameArmL, nameArmR. -> ({part: object}, yaw)"""
    P, J = raven_parts(**q); O = {}; at = V(at); Q = rot(ang-90, "Z")
    if not q.get("sit"): P["Body"] += P.pop("Legs")
    for n, L in P.items(): o = join(put(L, at, (0, 0, ang-90), k), name if n == "Body" else name+n); O[n] = pivot(o, at+Q @ (J[n]*k)); parent(O[n], par if n == "Body" else O["Body"])
    return O, ang-90
def swing(d0, d1): return [math.degrees(a) for a in V(d0).rotation_difference(V(d1)).to_euler("XYZ")]
def rapier(d=(0, .35, 1), l=.62):
    """A long thin blade from the hand at the origin, a silver bowl round the hand."""
    d = V(d).normalized(); return [aim(o, (0, 0, 0), d) for o in (lathe([(.017, -.10), (.017, .03)], color="3a3040", sides=4, bevel=0), lathe([(.030, .0), (.062, .035), (.058, .042), (0, .040)], color=silver, sides=8, bevel=0, kind="metal"), lathe([(.027, .03), (.020, l*.7), (0, l)], color=mul(SILVER, 1.25), sides=4, bevel=0, kind="metal"), ball(.024, (0, 0, -.11), SILVER, detail=1, kind="metal"))]
def lamp(at, base, s=1.2, name="Lamp"):
    """A pale lantern that swings: (object, keys for idle)."""
    o = place(lantern(s, "frost"), at); o.name = name; pivot(o, at); parent(o, base); a = 5+2*(sum(at) % 1); return o, {"rot": [(TI*k/12, (a*math.sin(4*math.pi*k/12), a*.7*math.sin(4*math.pi*k/12+1), 0)) for k in range(13)]}
def walls(l, w, h, at=(0, 0), ang=0, seed=1, base=.17, bare=False):
    """A low house body: slate footing, pale plaster, dark crooked posts. l along X."""
    b = [cbox((l, w, h), (0, 0, TOP-.02), lambda p, n: mul(PLASTER, .92 if n.y > 0 else 1.0), ch=0)]
    if bare: return put(b, (*at, 0), (0, 0, ang))
    b += [cbox((l+.07, w+.07, base), (0, 0, TOP-.03), lambda p, n: mul("7c8197", 1.35 if n.z > .3 else .95), ch=.02)]; R = random.Random(seed)
    for x in (-l/2, l/2):
        for y in (-w/2, w/2): b.append(rail((x+R.uniform(-.02, .02), y, TOP), (x, y, TOP+h-.02), .10, .10, WOODD, seed))
    return put(b, (*at, 0), (0, 0, ang))
def slates(P, rows, n, seed=1, colors=SLATES, lip=.030, chip=.16, slip=.10):
    """Single slates on any surface P(u, t) -> point (u along, t from eave to ridge, outside where u x t looks), 6 triangles each; n = how many in a row, a number or n(row)."""
    R = random.Random(seed); mb = MB(); nn = lambda u, t: (P(min(1, u+.02), t)-P(max(0, u-.02), t)).cross(P(u, min(1, t+.02))-P(u, max(0, t-.02))).normalized()
    for i in range(rows):
        m = n(i) if callable(n) else n; J = [0]+[(j+(.5 if i % 2 else 1)+R.uniform(-.12, .12))/m for j in range(m if i % 2 else m-1)]+[1]; dt = 1/rows
        for a, b in zip(J, J[1:]):
            w = b-a; a, b = a+w*.03, b-w*.03; q = -R.uniform(.1, .3)*dt if i and R.random() < slip else 0; t0, t1 = max(0, i*dt-(.12*dt if i else 0)+q), min(1, (i+1.25)*dt+q); c = tone(R.choice(colors), .10, .5, R); N = nn((a+b)/2, (t0+t1)/2); r = R.random(); up_ = lip*R.uniform(.8, 1.4)
            lo = [(a, t0+dt*(.45 if r < chip else .24)), (a+w*(.42 if r < chip else .2), t0+R.uniform(0, .06)*dt), (b-w*(.42 if chip < r < 2*chip else .2), t0+R.uniform(0, .06)*dt), (b, t0+dt*(.45 if chip < r < 2*chip else .24))]
            L = [P(u, t)+N*up_ for u, t in lo]; K = [P(u, t)+N*.002 for u, t in lo[1:3]]; hi = mix(mul(c, 1.35), "c9d3ee", .22); mb.face(L+[P(b, t1)+N*.006, P(a, t1)+N*.006], [mul(c, 1.1), hi, hi, mul(c, 1.1), mul(c, .62), mul(c, .62)], N); mb.face((K[0], K[1], L[2], L[1]), mul(c, .5), L[1]-P(a, t1))
    G = 5
    for i in range(G): mb.face([P(i/G, 0), P((i+1)/G, 0), P((i+1)/G, 1), P(i/G, 1)], mul(colors[1], .45), nn((i+.5)/G, .5))
    return spare(mb.obj(name="slates"))
def roof(l, w, z, h, rows=4, n=8, seed=3, over=.12, gable=PLASTER, lift=.12, sag=.05, reach=.12, ends=(1, 1), flare=.06, board=.075):
    """A heavy house roof, ridge along X, on walls l by w whose top is at z: it sags in its middle, its ridge turns up and reaches out beyond the eaves. ends = which gables are closed and have boards."""
    W = w/2+over; H = h*W/(w/2); z0 = z+h-H+.03; E = l/2+over*.8; f = lambda s: (lambda u, t: (lambda q: V((q*(E+reach*t), s*W*(1-t), z0+H*t+flare*(1-t)**3+(lift*q*q-sag)*(.25+.75*t))))((2*u-1)*-s)); b = []
    for s in (1, -1): b.append(slates(f(s), rows, n, seed+s))
    F = f(1)
    for q in (-1, 1):
        if not ends[q > 0]: continue
        g = MB(); top = z0+H+(lift-sag); g.face([(q*(l/2+.01), y, k) for y, k in ((-w/2, z-.02), (w/2, z-.02), (w/2, z+.03), (0, top-.09), (-w/2, z+.03))], gable, (q, 0, 0)); b.append(g.obj())
        for s in (1, -1):          # the two boards of the gable, a little longer than the roof
            e = f(s); u = 0 if (q > 0) == (s > 0) else 1; p0, p1, p2 = e(u, 0), e(u, .5), e(u, 1); o = V((q*.02, 0, .015)); b += [rail(p0+o+(p0-p1)*.10, p1+o, .055, board*1.35, WOOD, s, (q, 0, .2)), rail(p1+o, p2+o+(p2-p1)*.10, .055, board*1.35, WOOD, s+3, (q, 0, .2))]
        b.append(rail((q*(l/2+.03), 0, z), (q*(l/2+.03), 0, top-.12), .06, .05, WOODD, 2, (q, 0, 0)))
    N = 4; pr = [F(i/N, 1)+UP*.035 for i in range(N+1)]; b += [rail(p, q, .10, .075, WOODL if i % 2 else WOOD, i) for i, (p, q) in enumerate(zip(pr, pr[1:]))]; return join(b, "roof")
def spire(r, z, h, rows=5, n=lambda i: max(1, 4-i), seed=5, bend=(0, 0), flare=.10):
    """A steep four-sided slate cap on a square of half side r, bent at its tip."""
    top = V((bend[0], bend[1], z+h)); b = []
    for k in range(4):
        A, B = (V((math.sqrt(2)*r*math.cos(math.radians(90*j-45)), math.sqrt(2)*r*math.sin(math.radians(90*j-45)), z)) for j in (k, k+1)); c = lambda t: V((bend[0]*t*t, bend[1]*t*t, z+h*t))
        P = lambda u, t, A=A, B=B: c(t)+((A.lerp(B, u))-UP*z)*(max(.004, (1-t))**(1+flare*3)); b.append(slates(P, rows, n, seed+k)); b += [tube([P(0, t)+(P(0, t)-c(t)).normalized()*.02 for t in (0, .3, .65, 1)], [.028, .024, .02, .012], lit(WOODL, 1.2, .8), 4)]
    return join(b, "spire")
def hole(w, h, glow="window", round_=True):
    """A lit window with a dark frame and a cross, facing +Y, its sill at z=0."""
    O = arch(w, h, 2) if round_ else [(-w/2, 0), (w/2, 0), (w/2, h), (-w/2, h)]; g = MB(); g.face([V((x, .012, z)) for x, z in O], "gold", (0, 1, 0)); mb = MB(); n = len(O); c = V((0, 0, h*.45))
    for i in range(n):
        p, q = V((O[i][0], 0, O[i][1])), V((O[(i+1) % n][0], 0, O[(i+1) % n][1])); P, Q = c+(p-c)*1.32, c+(q-c)*1.32; y = V((0, .035, 0)); mb.face((p+y, q+y, Q+y, P+y), mul(WOOD, 1.25 if (p+q).z > h else 1.0), (0, 1, 0)); mb.face((P, Q, Q+y, P+y), mul(WOODD, 1.1), (P+Q)/2-c)
    for a, z0, z1 in ((.010, 0, h*.96), (w*.48, h*.45-.010, h*.45+.010)): mb.face([V((x, .024, z)) for x, z in ((-a, z0), (a, z0), (a, z1), (-a, z1))], WOODD, (0, 1, 0))
    return [g.obj("glow_"+glow), mb.obj()]
# ================================================================ 1 the Toll House
# Made in a frame of its own: +X along the beam (30 degrees south of east in the world), the origin on the hexagon of the house's end; its ground goes on to x = 4.33.
# The beam turns at the very edge of that ground and lies, when it is down, across the two hexagons the tower reaches (x = 4.33 to 7.79): what it bars is what it covers. Open it stands up steeply.
AT1 = V((-.3, .5196, 0)); W1 = lambda p: AT1+rot(-30, "Z") @ V(p); home = lambda L: put(L, AT1, (0, 0, -30))
PIV = V((3.94, 0, .84)); UPA = 54; JOINT = 5.66; END = 7.62
def lifted(L, a=UPA):
    """What was made on the beam as it lies, turned up to where it waits."""
    m = Matrix.Translation(PIV) @ Matrix.Rotation(math.radians(-a), 4, "Y") @ Matrix.Translation(-PIV)
    for o in L: o.data.transform(m)
    return home(L)
def on_beam(p, a=UPA): return W1(PIV+rot(-a, "Y") @ (V(p)-PIV))
def toll_house():
    foot = slate_foot("toll_house", lambda x, y: x > 2); H = []
    # ---- the squat house: a long roof over two hexagons, a gable over the third; the roof sags in the middle and turns up at its ends
    l, xm, w, h, ht = 2.36, -1.16, 1.14, .50, .66; b = walls(l, w, h, (xm, 0), 0, 1)+[place(roof(l, w, TOP+h, ht, 4, 8, 3), (xm, 0, 0))]
    b2 = walls(1.45, .98, h-.03, (-.866, -1.22), 90, 2)+[place(roof(1.86, .98, TOP+h-.02, .60, 4, 6, 5, ends=(1, 0)), (-.866, -1.02, 0), (0, 0, 90))]; z0 = TOP+h
    H += b+b2
    yf = -1.955; H += put([door(.27, .42, WOOD, 2, True, "8b90a6", True)], (-.866, yf, TOP-.01), (0, 0, 180)); H += put([disc(.17, .035, SILVER, 12, field=VIOLET)], (-.866, yf-.05, .90), (0, 0, 180))+[rail((-.866+s*.44, yf-.02, .60), (-.866+s*.02, yf-.05, 1.14), .06, .05, WOODD, s) for s in (-1, 1)]
    H += put(hole(.15, .20), (-.10, -w/2-.005, .33), (0, 0, 180))+put(hole(.15, .20), (-1.72, -w/2-.005, .33), (0, 0, 180))+put(hole(.16, .20), (.03, .30, .32), (0, 0, -90))
    # ---- a crooked chimney
    H += [hewn(.30-.02*i, .28-.02*i, .20, (-1.95+.035*i*(1 if i % 2 else -.4), .10, 1.00+.185*i), "8b90a6", (0, 0, 7*i-9), seed=i, ch=.02) for i in range(4)]+[cbox((.36, .34, .07), (-1.93, .10, 1.72), "9aa0b6", (4, 3, 8), ch=.015)]
    # ---- the two posts the beam turns between, at the edge of the road
    px = PIV.x
    for s in (-1, 1): H += [beam((px, s*.225, TOP-.02), (px, s*.225, PIV.z+.30), .17, .19, WOODD, V((1, 0, 0)), 1, True, 6+s), rail((px-.02, s*.56, TOP-.02), (px-.02, s*.24, .66), .085, .085, WOOD, s), rail((px-.56, s*.30, TOP-.02), (px-.03, s*.26, .74), .08, .08, WOOD, s), aim(cone(.10, .17, (0, 0, 0), SILVER, 4, bevel=0, kind="metal", spin=.5), (px, s*.225, PIV.z+.30), UP), strap((px, s*.225, PIV.z-.20), UP, .17, .19, .06, "iron", V((1, 0, 0)), True)]
    H += [aim(lathe([(.05, 0), (.05, .64)], color=silver, sides=7, bevel=0, kind="metal"), (px, -.32, PIV.z), (0, 1, 0)), cbox((.62, 1.06, .06), (px-.08, 0, TOP-.02), WOODD, ch=.012)]
    # ---- a low fence from the house to them, so that nobody walks round the bar; before it the table where one pays
    for x in (1.02, 1.92, 2.80): H.append(rail((x, .62, TOP-.02), (x+.02, .63, .56), .10, .10, WOODD, x))
    H += [rail((.60, .63, z), (3.36, .60, z+.02), .05, .085, WOOD, 3+z) for z in (.30, .47)]
    # ---- on the paving: a milestone, a sack of silver
    H += [hewn(.20, .16, .36, (3.98, -.66, TOP-.02), "9aa0b6", (0, 0, 25), taper=.78, seed=5)]
    H += [rail((x, y, TOP-.02), (x, y, .44), .07, .07, WOODD, x+y) for x in (2.44, 2.98) for y in (-.60, -.40)]+[place(plank(.74, .34, .06, WOODL, 0, 1, 4), (2.71, -.50, .44))]+coins((2.60, -.50, .50), .12, .08, 7, 8)+[cbox((.20, .15, .05), (2.88, -.48, .50), VIOLET, (0, 0, 12), ch=.01)]
    base = strip_down(join(home(H), "Base"), -.8)
    # ---- the beam: two pieces, the outer one may snap off; a stone chest holds it up
    bands = lambda a, b, first, n: [strap((a+(b-a)*(k+.5)/n-.13, 0, PIV.z), (1, 0, 0), .235, .255, .26, ("7d5cab", "a8a2ba")[(k+first) % 2], UP, False) for k in range(n)]
    B = [beam((px-.76, 0, PIV.z), (JOINT, 0, PIV.z), .23, .25, WOOD, UP, 2, True, 3), hewn(.42, .34, .40, (px-.55, 0, PIV.z-.20), "8f95ac", rough=.03, ch=.03, seed=4)]+[strap((px+x, 0, PIV.z), (1, 0, 0), .37, .43, .05, "iron", UP, True) for x in (-.68, -.47)]+[strap((x, 0, PIV.z), (1, 0, 0), .25, .27, .07, "iron", UP) for x in (px+.24, JOINT-.09)]+bands(px+.40, JOINT-.12, 0, 3)
    E = [beam((JOINT, 0, PIV.z), (END, 0, PIV.z), .22, .24, WOODL, UP, 2, True, 4), strap((JOINT+.02, 0, PIV.z), (1, 0, 0), .24, .26, .08, SILVERD, UP), strap((END-.12, 0, PIV.z), (1, 0, 0), .24, .26, .08, SILVERD, UP)]+bands(JOINT+.12, END-.16, 1, 4)+[tube([(JOINT+.62, 0, PIV.z-.02), (JOINT+.62, -.22, PIV.z-.02)], [.018, .016], "iron", 5, "metal")]
    bm_ = pivot(join(lifted(B), "Beam"), on_beam(PIV)); parent(bm_, base); tip = pivot(join(lifted(E), "BeamTip"), on_beam((JOINT, 0, PIV.z))); parent(tip, bm_); idle, fire, bro = {}, {}, {}
    # what hangs from it hangs straight down: a silver coin as its sign, a lantern at its end
    p = on_beam((JOINT+.62, -.21, PIV.z-.02)); sg = put([disc(.21, .045, SILVER, 12, field=VIOLET)], p-UP*.29, (0, 0, -30))+[tube([p-UP*.0, p-UP*.12], [.010, .010], "iron", 4, "metal")]; sg = pivot(join(sg, "Sign"), p); parent(sg, tip); q = on_beam((END-.05, 0, PIV.z-.12)); ln, k_ = lamp(q, tip, 1.7)
    # ---- the keeper: long violet coat, three-cornered hat, one hand out
    me, yw = raven("Keeper", W1((3.34, -.60, TOP)), -58, base, 1.2, hat="tricorn", hands=((-.20, .16, .22), (.15, .30, .40)), hold=lambda s: [place(o, (0, .06, -.02)) for o in [lathe([(.03, -.02), (.085, .02), (.095, .05), (.075, .045), (0, .025)], color=silver, sides=9, bevel=0, kind="metal")]] if s > 0 else [ball(.075, (0, .02, -.09), "8a5a3c", (1, 1, 1.15), 1), tube([(0, .02, -.02), (0, .02, .02)], [.028, .045], "a8754a", 6)])
    pn, kp = pennant(W1((-2.30, 0, 1.62)), .52, .22, 3, base, T=TI, c=VIOLET, trim=SILVER, ang=205); pole = join([tube([W1((-2.30, 0, 1.0)), W1((-2.30, 0, 1.78))], [.024, .018], lit(WOOD), 5), ball(.036, W1((-2.30, 0, 1.79)), SILVER, detail=1, kind="metal")], "Pole"); parent(pole, base)
    # ---- how it moves
    axis = lambda a: [math.degrees(x) for x in (rot(-30, "Z") @ rot(a, "Y") @ rot(30, "Z")).to_euler("XYZ")]; sm_ = lambda K, T: [(f/FPS, axis(float(smooth(K, f/FPS)[0]))) for f in range(round(T*FPS)+1)]; T = 2.4
    DROP = [(0, 0), (.12, -2.5), (.35, UPA+.6), (.43, UPA-4.2), (.53, UPA), (.58, UPA-1.4), (.64, UPA), (1.42, UPA), (2.02, -2.5), (2.22, .8), (T, 0)]; HANG = lambda K: [(t, -a) for t, a in K]
    idle[bm_] = {"rot": sm_([(0, 0), (TI/2, .9), (TI, 0)], TI)}; fire[bm_] = {"rot": sm_(DROP, T)}
    sw = [(0, 0), (.12, 6), (.35, -22), (.50, 26), (.72, -20), (.98, 13), (1.3, -7), (1.7, 3), (1.95, 16), (2.2, -10), (T, 0)]; both_ = [(t, float(smooth(sw, t)[0])-float(smooth(DROP, t)[0])) for t in sorted({k[0] for k in sw+DROP})]
    for o, a in ((ln, 1), (sg, .8)): fire[o] = {"rot": sm_([(t, float(smooth(sw, t)[0])*a-float(smooth(DROP, t)[0])) for t in sorted({k[0] for k in sw+DROP})], T)}; idle[o] = {"rot": sm_([(0, 0), (.6, 5*a), (1.2, 0), (1.8, -5*a), (2.4, 0), (3.0, 4*a), (TI, 0)], TI)}
    idle.update({me["ArmR"]: {"rot": turns(me["ArmR"], yw, [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.25, (10, 0, 0)), (1.5, (0, 0, 0)), (1.75, (10, 0, 0)), (2.0, (0, 0, 0)), (TI, (0, 0, 0))], TI)}, me["Skull"]: {"rot": turns(me["Skull"], yw, [(0, (0, 0, 0)), (.8, (0, 0, 24)), (1.6, (3, 0, 24)), (2.2, (0, 0, -14)), (3.0, (0, 0, -14)), (TI, (0, 0, 0))], TI)}, me["Body"]: {"rot": turns(me["Body"], yw, [(0, (0, 0, 0)), (TI/2, (-2.5, 0, 0)), (TI, (0, 0, 0))], TI)}})
    fire[me["ArmL"]] = {"rot": turns(me["ArmL"], yw, [(0, (0, 0, 0)), (.12, (95, 0, -20)), (.35, (35, 0, 0)), (.7, (0, 0, 0)), (T, (0, 0, 0))], T)}; fire[me["ArmR"]] = {"rot": turns(me["ArmR"], yw, [(0, (0, 0, 0)), (.5, (0, 0, 0)), (.75, (-14, 0, 0)), (.95, (16, 0, 0)), (1.1, (-10, 0, 0)), (1.25, (14, 0, 0)), (1.4, (-6, 0, 0)), (1.7, (0, 0, 0)), (T, (0, 0, 0))], T)}
    fire[me["Skull"]] = {"rot": turns(me["Skull"], yw, [(0, (0, 0, 0)), (.3, (10, 0, 20)), (.7, (-12, 0, 0)), (1.3, (-14, 0, 5)), (1.7, (0, 0, 0)), (1.85, (12, 0, 0)), (2.0, (-2, 0, 0)), (2.12, (10, 0, 0)), (T, (0, 0, 0))], T)}; fire[me["Body"]] = {"rot": turns(me["Body"], yw, [(0, (0, 0, 0)), (.2, (8, 0, 0)), (.38, (-12, 0, 0)), (.8, (-8, 0, 0)), (1.6, (-8, 0, 0)), (T, (0, 0, 0))], T), "loc": shifts(yw, [(0, (0, 0, 0)), (.35, (0, 0, 0)), (.43, (0, 0, .07)), (.52, (0, 0, 0)), (T, (0, 0, 0))], T, 1)}
    # the coins they pay: three fly in a bow into his bowl
    for i in range(3):
        o = put([disc(.052, .016, SILVER, 8, mark=False)], W1((3.62, -.70, .58)), (90, 0, 0)); o = pivot(join(o, "Pay"+(str(i+1))), W1((3.62, -.70, .58))); parent(o, base); t0 = .62+.22*i; far = rot(-30, "Z") @ V((1.9, .10-.25*i, -.1)); K = [(0, 0), (t0-.05, 0), (t0, 1), (t0+.36, 1), (t0+.42, 0), (T, 0)]
        fire[o] = {"loc": [(f/FPS, (lambda u: far*(1-u)+UP*(1.1*u*(1-u)*2))(max(0, min(1, (f/FPS-t0)/.36)))) for f in range(0, round(T*FPS)+1)], "rot": [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0+.18, (170, 0, 40)), (t0+.36, (350, 0, 60)), (T, (350, 0, 60))], "scale": [(f/FPS, 1 if t0 <= f/FPS <= t0+.38 else .001) for f in range(0, round(T*FPS)+1)]}; idle[o] = {"scale": [(0, .001), (TI, .001)]}; bro[o] = {"scale": [(0, .001), (1.2, .001)]}
    TB = 1.2; bro[bm_] = {"rot": sm_([(0, UPA), (.10, UPA), (.18, UPA-7), (.32, UPA+1), (.42, UPA), (TB, UPA)], TB)}; bro[tip] = {"rot": [(0, axis(0)), (.10, axis(0)), (.20, [a+b for a, b in zip(axis(-14), (0, 0, -10))]), (.45, [a+b for a, b in zip(axis(19), (6, 0, -22))]), (.55, [a+b for a, b in zip(axis(15), (4, 0, -21))]), (.66, [a+b for a, b in zip(axis(18), (6, 0, -22))]), (TB, [a+b for a, b in zip(axis(18), (6, 0, -22))])]}
    for o in (ln, sg): bro[o] = {"rot": sm_([(0, -UPA), (.2, -UPA+30), (.5, -UPA-30), (.8, -UPA-10), (TB, -UPA-16)], TB)}
    bro[me["Skull"]] = {"rot": turns(me["Skull"], yw, [(0, (0, 0, 0)), (.25, (18, 0, 0)), (.7, (-16, 0, 0)), (.85, (-12, 0, 16)), (1.0, (-12, 0, -16)), (TB, (-14, 0, 0))], TB)}; idle.update(kp); fire.update({o: {"rot": [(T*k/8, v) for k, (_, v) in enumerate(kp[o]["rot"])]} for o in kp}); bro.update({o: {"rot": [(TB*k/8, v) for k, (_, v) in enumerate(kp[o]["rot"])]} for o in kp})
    empty("Muzzle", W1((5.20, 0, .80)), base)
    # ---- level 2: a dormer that keeps watch over the road, a strongbox by the beam, silver bands, a second light at the door
    L = put(walls(.40, .46, .34, bare=True)+[roof(.46, .46, TOP+.33, .27, 2, 2, 9, .07, lift=.03, sag=0, reach=.05, ends=(1, 0))], (0, 0, 0))
    L = put(L, (-.18, -.36, .56), (0, 0, 90))+put(hole(.17, .22), (-.18, -.575, .78), (0, 0, 180))
    L += chest(.52, .36, .44, (1.62, .50, TOP-.01), 24, 3, 62)+coins((2.10, .56, TOP), .15, .07, 6, 4)
    L += [strap((.866*0-.866+s*.30, yf-.02, .62), UP, .06, .06, .05, SILVERD, UP, False) for s in (-1, 1)]; g = tube([(-.48, yf, .66), (-.46, yf-.10, .74), (-.45, yf-.20, .72)], [.017, .015, .012], "iron", 5, "metal"); L.append(g); lv = join(home(L), "Lv2"); parent(lv, base); l2, k2 = lamp(W1((-.45, yf-.20, .72)), lv, 1.35, "Lamp2"); idle[l2] = k2
    # ---- level 3: a crooked turret over the far end, a silver raven on it that turns with the wind
    L = put(walls(.70, .70, 1.05, (0, 0), 0, 11, .02), (-1.98, 0, .40))+[place(spire(.47, 0, .98, 5, lambda i: max(1, 4-i), 8, (-.20, 0)), (-1.98, 0, 1.46))]
    xt = -2.18; L += put(hole(.17, .28), (-2.0, -.36, 1.02), (0, 0, 180))+put(hole(.17, .28), (-1.62, 0, 1.02), (0, 0, -90))+[rail((-1.98+s*.36, -.36, .95), (-2.01+s*.36, -.36, 1.48), .07, .07, WOODD, s) for s in (-1, 1)]
    lv3 = join(home(L), "Lv3"); parent(lv3, lv); p = W1((xt, 0, 2.46)); vane = pivot(join(put(vane_(), p, (0, 0, -20)), "Vane"), p); parent(vane, lv3); idle[vane] = {"rot": [(0, (0, 0, 0)), (.9, (0, 0, 16)), (1.7, (0, 0, -8)), (2.6, (0, 0, 10)), (TI, (0, 0, 0))]}
    out(idle, fire, dict(broken=(1.2, bro)), 2.4, "toll_house", foot, {o for o in ()})
def vane_():
    """A silver raven on a rod, about .5 long, looking along +X."""
    O = [(-.34, .16), (-.30, .10), (-.12, .13), (.02, .10), (.06, .02), (.12, .10), (.18, .22), (.34, .20), (.19, .30), (.10, .33), (.0, .26), (-.14, .22)]; return [cprism(O, .035, color=lambda p, n: mul(SILVER, 1.2 if n.z > .2 else .9), kind="metal"), tube([(.05, 0, -.10), (.05, 0, .12)], [.022, .016], "iron", 5, "metal"), ball(.05, (.05, 0, -.02), SILVER, detail=1, kind="metal")]
def out(idle, fire, more, T, name, foot, skip=()):
    clip("idle", TI, idle, loop=True); clip("fire", T, fire)
    for n, (t, K) in more.items(): clip(n, t, K)
    odd = [o.name for o in bpy.context.scene.objects if o.parent is None and o.name not in ("Foot", "Base")]
    if odd: print("NOTE left lying about:", odd)
    shade_big(reach=.7, ao=.46); n = lambda o: (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(n(c_) for c_ in o.children); g = bpy.data.objects.get
    print("NOTE", name, tris(), "triangles; Foot", n(foot), "Lv2+3", n(g("Lv2")) if g("Lv2") else 0, "Lv3", n(g("Lv3")) if g("Lv3") else 0); export("towers", name); see(name)
def see(name, shape=None):
    """Pictures from the game's camera, by the processor. --see=1,2,3,f.35,b1.1 = levels, moments of fire, of another clip (x:clip:t)."""
    a = next((a for a in sys.argv if a.startswith("--see")), None)
    if not a: return
    views = a[6:].split(",") if "=" in a else ["1", "3", "f.35", "f.9"]; land = hexes(shape or name) if (shape or name) in shapes.CELLS else None; cpu(int(next((x[4:] for x in sys.argv if x.startswith("--n=")), 10)), 4); far = 15
    zoom = float(next((x[7:] for x in sys.argv if x.startswith("--zoom=")), 1)); at = next((tuple(float(q) for q in x[5:].split(",")) for x in sys.argv if x.startswith("--at=")), (0, 0, .5))
    for v in views:
        lvl = int(v) if v.isdigit() else 3; hide(["Lv2", "Lv3"], False)
        if lvl < 3: hide(["Lv3"])
        if lvl < 2: hide(["Lv2"])
        cl, t = (None, 0) if v.isdigit() else ("fire", float(v[1:])) if v[0] == "f" else (v.split(":")[1], float(v.split(":")[2])); pose(cl or "idle", t); bpy.context.view_layer.update(); shot("sw6_%s_%s" % (name, v.replace(":", "_")), at, far*zoom, 0, 52, (640, 470), ground=False)
    pose(None); print("OK pictures", name, flush=True)
def toll_house_trim(T):
    m = {}; sk = Skin([T["Base"]]); IR = "6d748e"
    # A1: broad iron bands round the beam. B3: long spikes in it, between the bands
    band = lambda x, w=.16: [strap((x-w/2, 0, PIV.z), (1, 0, 0), .285, .265, w, IR, UP)]
    m["A1_Beam"] = lifted(band(PIV.x+.34)+band(PIV.x+.86)+band(PIV.x+1.36)); m["A1_BeamTip"] = lifted(band(JOINT+.35)+band(JOINT+1.26))
    spike = lambda x, a: aim(cone(.050, .24, (0, 0, 0), lambda p, n: mul(SILVER, 1.1 if n.z > 0 else .8), 4, bevel=0, kind="metal"), V((x, 0, PIV.z))+V((0, math.cos(math.radians(a))*.105, math.sin(math.radians(a))*.115)), (0, math.cos(math.radians(a)), math.sin(math.radians(a))))
    m["B3_Beam"] = lifted([spike(x, a) for x in (PIV.x+.50, PIV.x+.69, PIV.x+1.03, PIV.x+1.19, PIV.x+1.52) for a in (90, 215, -35)]); m["B3_BeamTip"] = lifted([spike(x, a) for x in (JOINT+.20, JOINT+.64, JOINT+.92, JOINT+1.46, JOINT+1.72) for a in (90, 215, -35)])
    # B1: a bowl nobody could call modest
    b = [lathe([(.12, 0), (.15, .02), (.27, .13), (.325, .27), (.345, .29), (.325, .30), (.29, .27), (0, .24)], color=lambda p, n: mul(SILVER, 1.15 if n.z > .3 else .72+.9*max(0, p.z)), sides=14, bevel=0), hoop(.285, .15, .035, 14, 0, VIOLET, .02, kind="vc")]+coins((0, 0, .24), .27, .20, 16, 3, big=.062); m["B1"] = home(put(b, (1.92, -.36, TOP)))
    # A2: the price list: from the ridge over the slates to the ground, where it is still rolled up
    y0, X = -1.28, [-.80, -.66, -.52, -.38, -.27]; P = [V((x, y0, sk.on(*W1((x, y0, 0)).xy)[0].z+.045)) for x in X]; P += [V((-.215, y0, P[-1].z-.10)), V((-.20, y0, .34)), V((-.17, y0, TOP+.03)), V((-.08, y0-.02, TOP+.02))]; mb = MB(); w = .20
    for p, q in zip(P, P[1:]):
        n = (q-p).cross(V((0, 1, 0))); n = n if n.z > 0 or n.x > 0 else -n; n.normalize(); mb.face((p-V((0, w, 0)), p+V((0, w, 0)), q+V((0, w, 0)), q-V((0, w, 0))), mul("f2e6c6", 1.05 if n.z > .4 else .92), n); L = (q-p).length; k = max(1, int(L/.075))
        for i in range(k): c = p.lerp(q, (i+.5)/k)+n*.006; e = (q-p).normalized()*.014; r = .13*(1 if (i*7+int(p.x*100)) % 3 else .7); mb.face([c-e+V((0, -.14, 0)), c+e+V((0, -.14, 0)), c+e+V((0, r, 0)), c-e+V((0, r, 0))], "4a4258", n)
    b = [spare(mb.obj()), tube([(-.075, y0-.02-w-.01, TOP+.055), (-.075, y0-.02+w+.01, TOP+.055)], [.055, .055], lit("f2e6c6", 1.05, .8), 8), tube([P[0]+V((0, -w-.05, .02)), P[0]+V((0, w+.05, .02))], [.035, .035], WOODL, 6), place(lathe([(.055, 0), (.05, .018), (0, .02)], color=VIOLETL, sides=8, bevel=0), P[4]+V((.02, .08, .02)), (0, 50, 0))]; m["A2"] = home(b)
    # B2: a counting frame as high as a door
    b = [rail((s*.29, 0, 0), (s*.27, 0, .92), .075, .075, WOOD, s) for s in (-1, 1)]+[rail((-.34, 0, .92), (.34, 0, .92), .085, .08, WOODL, 3), rail((-.32, 0, .13), (.32, 0, .13), .07, .06, WOOD, 4)]+[rail((s*.29, -.16, .02), (s*.29, .16, .02), .07, .05, WOODD, s) for s in (-1, 1)]
    for i, (k, g) in enumerate(((5, 2), (3, 4), (6, 1), (2, 4))):
        z = .27+.165*i; b.append(tube([(-.27, 0, z), (.27, 0, z)], [.010, .010], "iron", 4, "metal"))
        for j in range(k+g): x = -.235+.062*j if j < k else .235-.062*(k+g-1-j); b.append(place(lathe([(.012, -.026), (.062, 0), (.012, .026)], color=lit((SILVER, VIOLETL, SILVER, "e0b66a")[i], 1.2, .8), sides=6, bevel=0), (x, 0, z), (0, 90, 0)))
    m["B2"] = home(put(b, (.40, -.58, TOP), (0, 0, 24)))
    # A3: a second beam on two forked posts beside the first
    b = [beam((1.02, .46, .92), (3.62, .46, .92), .19, .20, WOODL, UP, 1, True, 9)]+[strap((x, .46, .92), (1, 0, 0), .20, .19, .07, "iron", UP) for x in (1.14, 3.44)]
    for x in (1.10, 3.30): b += [rail((x, .46, TOP), (x, .46, .82), .10, .10, WOODD, x)]+[rail((x, .46+s*.02, .74), (x, .46+s*.15, 1.06), .06, .06, WOODD, s) for s in (-1, 1)]
    m["A3"] = home(b); return m
# ================================================================ 2 the Hiring Hall
AT2 = V((0, 1.0392, 0)); SIDE = {1: -30, -1: 210}          # the two wings: +X runs outward along each; the yard lies at y = -side
def wing(L, s): return put(L, AT2, (0, 0, SIDE[s]))
def wp(s, x, y, z=0.0): return AT2+rot(SIDE[s], "Z") @ V((x, -s*y, z))          # y = how far toward the yard
def hiring_hall():
    foot = slate_foot("hiring_hall", front=False); H = []; h = .42; z0 = TOP+h; yd = -90
    # ---- two long low wings, their backs to the enemy, their windows and benches to the yard; violet slates: the house of the free blades
    dye = lambda o: (o, [setattr(l, "color", (*mul((l.color[0]*1.55, l.color[1]*.80, l.color[2]*2.05), 1), 1)) for l in o.data.color_attributes["Col"].data if l.color[2] > l.color[0]*1.15 and l.color[0] < .30])[0]
    for s in (1, -1):
        l, w, xm, yc = 3.50, .84, 2.34, s*.20; b = walls(l, w, h, (xm, yc), 0, 3+s)+[place(dye(roof(l, w, z0, .50, 3, 9, 13+s, ends=(0, 1) if s > 0 else (0, 1), lift=.16, sag=.07)), (xm, yc, 0))]; f = 180 if s > 0 else 0; ye = yc-s*w/2
        for x in (1.02, 1.95, 2.88, 3.72): b += put(hole(.17, .21), (x, ye-s*.005, .28), (0, 0, f))
        for x in (1.45, 2.42, 3.32): b.append(rail((x, ye-s*.02, TOP), (x, ye-s*.02, z0), .08, .07, WOODD, x))
        b += [place(plank(1.55, .19, .05, WOODL, 0, 1, 5+s), (1.72, ye-s*.17, .315)), place(plank(1.0, .19, .05, WOOD, 0, 1, 8+s), (3.12, ye-s*.17, .315))]+[cbox((.07, .16, .20), (x, ye-s*.17, TOP-.01), WOODD, ch=0) for x in (1.08, 2.36, 2.72, 3.52)]
        H += wing(b, s)
    # ---- crooked chimney at the right end, a stack of kegs at the left one
    H += wing([hewn(.32-.02*i, .30-.02*i, .22, (3.55+.03*i*(1 if i % 2 else -1), .40, .62+.20*i), "8b90a6", (0, 0, 8*i-9), seed=i, ch=.02) for i in range(4)]+[cbox((.37, .35, .07), (3.55, .40, 1.40), "9aa0b6", (4, 3, 8), ch=.015)], 1)
    # ---- the house in the middle: its gable looks into the yard, a warm door, over it the great coin
    w, l = 1.20, 1.30; ym = 1.10; H += walls(l, w, .74, (0, ym), 90, 1, .2)+[place(dye(roof(l+.24, w, TOP+.74, .74, 4, 5, 21, ends=(1, 1), lift=.14, reach=.20, board=.09)), (0, ym-.02, 0), (0, 0, 90))]; yf = ym-l/2; g = MB(); g.face([V((x, yf-.012, TOP+.02+z)) for x, z in arch(.36, .56, 3)], "gold", (0, -1, 0)); H.append(g.obj("glow_window"))
    H += [rail((s*.23, yf-.03, TOP), (s*.23, yf-.03, TOP+.60), .09, .08, WOOD, s) for s in (-1, 1)]+[rail((-.32, yf-.05, TOP+.63), (.32, yf-.05, TOP+.63), .11, .10, WOODL, 4), cbox((.62, .26, .07), (0, yf-.14, TOP-.02), "a2a8bd", ch=.02)]; H += put(hole(.16, .24), (-.44, yf-.005, .44), (0, 0, 180))+put(hole(.16, .24), (.44, yf-.005, .44), (0, 0, 180))
    H += [rail((0, yf+.10, 1.66), (0, yf-.36, 1.70), .08, .09, WOOD, 6), rail((0, yf-.02, 1.38), (0, yf-.26, 1.64), .05, .05, WOODD, 7)]; pc = V((0, yf-.28, 1.65))
    for s in (-1, 1): H += [rail((s*.84, yf-.20, TOP-.02), (s*.84, yf-.20, .52), .09, .09, WOODD, s)]
    base = strip_down(join(H, "Base"), -.8); idle, fire = {}, {}; T = 2.4
    coin = put([disc(.46, .08, SILVER, 16, field=VIOLET)], pc-UP*.52)+[tube([pc, pc-UP*.10], [.018, .018], "iron", 4, "metal")]; coin = pivot(join(coin, "Coin"), pc); parent(coin, base); idle[coin] = {"rot": [(0, (0, 0, -7)), (TI/2, (0, 0, 7)), (TI, (0, 0, -7))]}; fire[coin] = {"rot": [(f/FPS, (0, 0, 720*(1-(1-min(1, f/FPS/1.9))**2.4))) for f in range(round(T*FPS)+1)]}
    O = arch(.35, .55, 3); lf = MB(); lf.face([V((x, 0, z)) for x, z in O], WOOD, (0, -1, 0)); lf.face([V((x, .03, z)) for x, z in O], WOODD, (0, 1, 0)); D = [lf.obj()]+[cbox((.012, .012, .46), (x, -.004, .02), WOODD, ch=0) for x in (-.09, 0, .09)]+[cbox((.32, .02, .04), (0, -.008, z), "iron", ch=0, kind="metal") for z in (.10, .34)]+[ball(.026, (.12, -.03, .24), SILVER, detail=1, kind="metal")]; hg = V((-.175, yf-.04, TOP+.02)); door_ = pivot(join(put(D, (0, yf-.04, TOP+.02)), "Door"), hg); parent(door_, base); fire[door_] = {"rot": [(0, (0, 0, 0)), (.15, (0, 0, 0)), (.38, (0, 0, -108)), (.48, (0, 0, -96)), (1.85, (0, 0, -100)), (2.2, (0, 0, 3)), (T, (0, 0, 0))]}
    # ---- the hired blades
    def duelist(n, s, x, par, seat=True, **q):
        yaw = SIDE[s]-90 if s > 0 else SIDE[s]+90; k = 1.18; O_, yw = raven(n, wp(s, x, .40, TOP), yaw, par, k, sit=(.335-TOP+.03)/k, hold=lambda a: rapier((.75, .55, .30), .76) if a > 0 else [], hands=((-.13, .17, .29), (.17, .17, .30)), **q); up_ = [(0, (0, 0, 0)), (.30, (0, 0, 0)), (.42, (-0, -.02, -.02)), (.62, (0, .19, .16)), (.70, (0, .20, .13)), (1.85, (0, .20, .13)), (2.18, (0, .01, .02)), (T, (0, 0, 0))]; d = .10*(s > 0)+.06*(x > 2); sh = lambda K: [(t if t in (0, T) else min(T-.02, t+d*(1-t/T)), v) for t, v in K]
        B, L, S, A, C = O_["Body"], O_["Legs"], O_["Skull"], O_["ArmR"], O_["ArmL"]; fire[B] = {"loc": shifts(yw, sh(up_), T), "rot": turns(B, yw, sh([(0, (0, 0, 0)), (.42, (-16, 0, 0)), (.66, (3, 0, 0)), (1.15, (0, 0, 0)), (1.30, (-10, 0, 14)), (1.55, (0, 0, 0)), (1.85, (0, 0, 0)), (2.0, (-14, 0, 0)), (T, (0, 0, 0))]), T)}
        fire[L] = {"rot": turns(L, yw, sh([(0, (0, 0, 0)), (.34, (0, 0, 0)), (.64, (-44, 0, 0)), (1.85, (-44, 0, 0)), (2.18, (0, 0, 0)), (T, (0, 0, 0))]), T)}; fire[A] = {"rot": turns(A, yw, sh([(0, (0, 0, 0)), (.55, (0, 0, 0)), (.86, swing((.75, .55, .30), (.05, .22, 1))), (1.14, swing((.75, .55, .30), (.05, .22, 1))), (1.30, swing((.75, .55, .30), (.35, 1, .12))), (1.60, swing((.75, .55, .30), (.35, 1, .18))), (1.85, (0, 0, 0)), (T, (0, 0, 0))]), T)}; fire[S] = {"rot": turns(S, yw, sh([(0, (0, 0, 0)), (.25, (10, 0, 0)), (.60, (6, 0, 0)), (1.0, (12, 0, 0)), (1.3, (-4, 0, 0)), (T, (0, 0, 0))]), T)}
        fire[C] = {"rot": turns(C, yw, sh([(0, (0, 0, 0)), (.6, (0, 0, 0)), (.95, (-40, 20, 0)), (1.6, (-30, 15, 0)), (2.1, (0, 0, 0)), (T, (0, 0, 0))]), T)}; return O_, yw
    a, ya = duelist("Duel1", -1, 1.42, base, coat="6b4a96", vest="9a93a8", hat="tall", hatc="3a3850", scarf="b46a5a"); b, yb = duelist("Duel2", 1, 1.52, base, coat="3f6f74", vest="b0a890", hat="plume", hatc="34364e", scarf="c9a04e")
    idle[a["Skull"]] = {"rot": turns(a["Skull"], ya, [(0, (0, 0, 0)), (1.4, (-24, 0, 6)), (2.1, (-30, 0, 8)), (2.35, (8, 0, 0)), (2.7, (2, 0, -8)), (TI, (0, 0, 0))], TI)}; idle[a["Body"]] = {"rot": turns(a["Body"], ya, [(0, (0, 0, 0)), (2.1, (-7, 0, 0)), (2.35, (3, 0, 0)), (TI, (0, 0, 0))], TI)}
    tap = [(0, (0, 0, 0))]+[(.3*i, (7 if i % 2 else 0, 0, 0)) for i in range(1, 12)]+[(TI, (0, 0, 0))]; idle[b["Legs"]] = {"rot": turns(b["Legs"], yb, tap, TI)}; idle[b["Skull"]] = {"rot": turns(b["Skull"], yb, [(0, (0, 0, 0)), (.6, (0, 0, 32)), (1.5, (4, 0, 32)), (2.0, (0, 0, -26)), (3.0, (0, 0, -26)), (TI, (0, 0, 0))], TI)}
    pn, kp = pennant((0, 1.66, 2.16), .56, .24, 3, base, T=TI, c=VIOLET, trim=SILVER, ang=20); idle.update(kp); fire.update({o: {"rot": [(T*k/8, v) for k, (_, v) in enumerate(kp[o]["rot"])]} for o in kp}); pole = join([tube([(0, 1.66, 1.4), (0, 1.66, 2.34)], [.026, .020], lit(WOOD), 5), ball(.04, (0, 1.66, 2.35), SILVER, detail=1, kind="metal")], "Pole"); parent(pole, base)
    for s in (-1, 1): o, k_ = lamp((s*.84, yf-.20, .54), base, 1.5, "Lamp%d" % (s+2)); place(o, (0, 0, .36)); idle[o] = {"rot": [(0, (0, 0, 0)), (TI, (0, 0, 0))]}
    empty("Muzzle", (0, .18, .35), base)
    # ---- level 2: pale lanterns on posts along both wings, a dormer on each, a third blade
    L = []
    for s in (1, -1):
        b = []
        for x in (2.52, 3.92): b += [rail((x, -s*.62, TOP-.02), (x+.03, -s*.62, 1.02), .07, .07, WOODD, x), rail((x+.03, -s*.64, .98), (x+.03, -s*.40, 1.0), .05, .05, WOOD, x)]+put([lantern(1.7, "frost")], (x+.03, -s*.45, .96))
        q = roof(.34, .40, .30, .24, 2, 2, 9, .07, lift=.03, sag=0, reach=.05, ends=(1, 0)); d = put(walls(.34, .40, .32, bare=True), (0, 0, -.02))+[q]; b += put(d, (2.42, -s*.06, .54), (0, 0, 90 if s > 0 else -90))+put(hole(.17, .20), (2.42, -s*.24, .66), (0, 0, 180 if s > 0 else 0)); L += wing(b, s)
    L += put([cloth(.30, .56, VIOLET, SILVER, seed=3)], (-.62, yf-.01, 1.10), (0, 0, 180))+put([cloth(.30, .56, VIOLET, SILVER, seed=4)], (.62, yf-.01, 1.10), (0, 0, 180)) if False else []
    lv = join(L, "Lv2"); parent(lv, base); duelist("Duel3", -1, 2.12, lv, coat="7a4a44", vest="a8a090", hat="tricorn", hatc="38364c")
    # ---- level 3: a tall crooked watch house on the middle one, a fourth blade
    L = put(walls(.74, .74, .95, (0, 0), 0, 11, .02), (0, 1.52, 1.05))+[place(dye(spire(.50, 0, 1.10, 5, lambda i: max(1, 4-i), 8, (.14, .10))), (0, 1.52, 2.10))]+put(hole(.20, .32), (0, 1.14, 1.62), (0, 0, 180))+[rail((s*.38, 1.14, 1.4), (s*.38, 1.14, 2.12), .075, .075, WOODD, s) for s in (-1, 1)]; lv3 = join(L, "Lv3"); parent(lv3, lv); p = V((.14, 1.62, 3.22)); vane = pivot(join(put(vane_(), p, (0, 0, -20)), "Vane"), p); parent(vane, lv3); idle[vane] = {"rot": [(0, (0, 0, 0)), (.9, (0, 0, 16)), (1.7, (0, 0, -8)), (2.6, (0, 0, 10)), (TI, (0, 0, 0))]}
    duelist("Duel4", 1, 2.22, lv3, coat="8a7a4a", vest="8d8a9c", hat="hood", hatc="4a3a66"); out(idle, fire, {}, T, "hiring_hall", foot)
def hiring_hall_trim(T):
    m = {}; yf = .45
    # A1: a rack of good rapiers right of the door. A3: the grudge list left of it
    b = [rail((s*.24, 0, 0), (s*.24, 0, .62), .06, .06, WOOD, s) for s in (-1, 1)]+[rail((-.28, 0, .56), (.28, 0, .56), .07, .06, WOODL, 3), rail((-.28, .02, .16), (.28, .02, .16), .07, .06, WOOD, 4)]
    for i in range(4): b += put(rapier((0, .10, -1), .60), (-.16+.107*i, -.07, .68))
    m["A1"] = put(b, (.56, .02, TOP), (0, 0, 8))
    b = [rail((s*.30, .02, 0), (s*.30, .02, .98), .075, .07, WOODD, s) for s in (-1, 1)]+[cbox((.66, .05, .56), (0, 0, .34), WOOD, ch=.01), rail((-.40, 0, .96), (.40, 0, .96), .20, .05, WOODL, 5)]; mb = MB()
    for i, (x, z, w, h, t) in enumerate(((-.19, .50, .20, .27, 4), (.05, .53, .19, .24, -6), (.22, .47, .16, .25, 5), (-.05, .40, .0, .0, 0))):
        if not w: continue
        c = math.cos(math.radians(t)); q = lambda u, v, y=-.03: V((x+u*c-v*math.sin(math.radians(t)), y, z+.12+u*math.sin(math.radians(t))+v*c)); mb.face([q(-w/2, -h/2), q(w/2, -h/2), q(w/2, h/2), q(-w/2, h/2)], "f2e6c6", (0, -1, 0)); mb.face([q(u*w, v*h, -.034) for u, v in ((-.28, -.25), (.28, -.25), (.33, .05), (.22, .15), (.20, .38), (.05, .20), (-.05, .20), (-.20, .38), (-.22, .15), (-.33, .05))], ("5f8f3f", "7f93a6", "86b23c")[i], (0, -1, 0))
        if i == 0: [mb.face([q(k*(-.46*w), -.42*h, -.038), q(k*(-.34*w), -.46*h, -.038), q(k*(.46*w), .42*h, -.038), q(k*(.34*w), .46*h, -.038)], "b8402f", (0, -1, 0)) for k in (1, -1)]
    m["A3"] = put(b+[mb.obj()], (-.58, .06, TOP), (-14, 0, -6))
    # B1: winter coats on a line before the left wing
    b = [rail((x, .62, TOP-.02), (x+.02, .62, 1.06), .07, .07, WOODD, x) for x in (2.66, 3.78)]+[rope((2.66, .62, 1.02), (3.78, .62, 1.02), .05, .012, 7)]
    for i, (x, c) in enumerate(((2.90, "8a4f3c"), (3.22, "4f6f58"), (3.54, "5b4a8a"))):
        g = MB(); R_ = [(1.0, .10, .05), (.95, .17, .07), (.72, .13, .07), (.42, .19, .09)]; N = 8; G = [[V((x+math.cos(2*math.pi*j/N)*rx, .62+math.sin(2*math.pi*j/N)*ry, z)) for j in range(N)] for z, rx, ry in R_]
        for u, v in zip(G, G[1:]):
            for j in range(N): e = (j+1) % N; g.face((u[j], u[e], v[e], v[j]), mul(c, 1.25 if j % 2 else .95), (u[j]+v[e])/2-V((x, .62, (u[j].z+v[e].z)/2)))
        g.face(G[0], mul(c, 1.3), UP); b += [spare(g.obj()), place(torus(.10, .045, color="d9d3c4", seg=8, sides=5, kind="vc"), (x, .62, .98), scale=(1, .8, .9))]+[tube([(x+s*.14, .62, .93), (x+s*.21, .62, .74), (x+s*.20, .61, .60)], [.06, .055, .05], lit(c, 1.3, .9), 6) for s in (-1, 1)]+[tube([(x+s*.205, .62, .63), (x+s*.20, .61, .58)], [.064, .062], "d9d3c4", 6) for s in (-1, 1)]
    m["B1"] = [place(o, AT2, (0, 0, SIDE[-1])) for o in b]
    # A2: a barrel as tall as a duelist, lying, with a tap over a bucket. B2: a long table, a fifth blade with his feet on it
    pr = [(.27, 0), (.33, .16), (.345, .33), (.33, .50), (.27, .66)]; bar = [lathe(pr, color=lambda p, n: tone(WOODL, .10, .4), sides=14, bevel=0)]+[lathe([(r, z), (r, z+.055)], color=lambda p, n: mul(SILVERD, 1.15), sides=14, bevel=0, kind="metal") for r, z in ((.305, .05), (.352, .20), (.352, .41), (.305, .56))]
    f = [aim(o, (0, .30, .37), (0, -1, 0)) for o in bar]+[aim(lathe([(.265, 0), (.265, .012), (0, .014)], color=WOOD, sides=14, bevel=0), (0, -.36, .37), (0, -1, 0)), tube([(0, -.37, .22), (0, -.50, .22), (0, -.52, .16)], [.032, .030, .022], SILVER, 6, "metal"), tube([(0, -.46, .22), (0, -.46, .31), (.05, -.46, .32)], [.016, .016, .02], SILVER, 5, "metal"), lathe([(.08, 0), (.105, .13), (.09, .13), (.08, .09), (0, .09)], (0, -.52, .0), lit(WOODL, 1.2, .9), 8, bevel=0)]+[rail((-.26, y, .05), (.26, y, .05), .08, .10, WOODD, y) for y in (.16, -.20)]
    m["A2"] = put(f, wp(1, 3.24, .40, TOP), (0, 0, SIDE[1]-4))
    b = [place(plank(1.15, .17, .05, WOODL if i else WOOD, 0, 1, 20+i), (0, -.09+.18*i, .30)) for i in range(2)]+[rail((x, y, 0), (x*.9, y*.8, .30), .06, .06, WOODD, x) for x in (-.46, .46) for y in (-.13, .13)]; mug = lambda x, y: [lathe([(.042, 0), (.048, .09), (.036, .09), (0, .075)], (x, y, .35), lit(SILVER, 1.2, .8), 7, bevel=0)]; b += mug(-.36, .05)+mug(-.20, -.08)+mug(.40, .02); m["B2"] = put(b, wp(1, 3.16, .60, TOP), (0, 0, SIDE[1]))
    P, J = raven_parts(coat="46608e", vest="b0a890", hat="tall", hatc="453a5c", scarf="d0a24e", sit=.20, hands=((-.20, -.02, .22), (.18, .16, .30)), hold=lambda a: [lathe([(.042, -.05), (.048, .05), (0, .04)], color=SILVER, sides=7, bevel=0)] if a > 0 else []); P["Legs"] = crook(P["Legs"], lambda v: J["Legs"]+rot(42, "X") @ (v-J["Legs"])); L = [o for q in P.values() for o in q]; L = crook(L, lambda v: V((0, 0, .22))+rot(10, "X") @ (v-V((0, 0, .22)))); m["B2"] += put(L, wp(1, 3.30, .30, TOP+.05), (0, 0, SIDE[1]-180), 1.18)
    # B3: the bell for the last round, on the ridge over the coin
    p = V((0, .70, 1.62)); b = [rail(p+V((s*.24, 0, -.10)), p+V((s*.20, 0, .52)), .07, .07, WOODD, s) for s in (-1, 1)]+[rail(p+V((-.30, 0, .54)), p+V((.30, 0, .54)), .09, .08, WOOD, 3), place(lathe([(.20, 0), (.185, .03), (.13, .12), (.115, .22), (.07, .29), (0, .31)], color=silver, sides=12, bevel=0, kind="metal"), p+UP*.18), place(ball(.05, (0, 0, 0), "iron", detail=1, kind="metal"), p+UP*.17), hoop(.150, .28, .03, 12, 0, VIOLETL, .015, kind="vc")]; b[-1] = place(b[-1], (p.x, p.y, p.z)); m["B3"] = b; return m
# ================================================================ 3 the Old Raven
# Made in a frame of its own: +X = where the beak points (30 degrees south of east), the origin under its breast; s = 1 the wing to the north, -1 the one to the south-west.
AT3 = V((.6429, -.3712, 0)); QUILLS = ("3b3580", "4f479c", "2c2960", "6157b4"); OLD = ("8d92b4", "a5abc8"); PLATE = "8e97ac"
BIG = lambda v: V((.84, 0, 1.24))+(v-V((.98, 0, 1.20)))*1.18          # the head is drawn small and set on large
def quill(L, w, at, d, up=UP, c=QUILLS[0], th=.035, tip=.30, cut=0.0, bend=0.0, seed=0):
    """A feather that is a plank: from `at` along d, flat side to `up`, a lighter edge and a rib; bend = its end hangs lower. ~18 triangles."""
    R = random.Random(seed); d = V(d).normalized(); up = V(up); up = (up-d*up.dot(d)).normalized(); x = d.cross(up); mb = MB(); w1 = w*R.uniform(.92, 1.08); f = lambda a, b, h=0: V(at)+d*(L*a)+x*(w1*b)+up*(h-bend*a*a)
    O = [(0, -.32), (.30, -.50), (1-tip, -.50), (1, -.10+cut), (1-tip*.45, .50), (.30, .50), (0, .32)]; I = [(a*.97+.012, b*.72) for a, b in O]; n = len(O); hi = mix(mul(c, 1.8), "b9c2e4", .34)
    for i in range(n): j = (i+1) % n; mb.face((f(*O[i]), f(*O[j]), f(*I[j], th*.5), f(*I[i], th*.5)), hi if O[i][1]+O[j][1] < .3 else mul(c, .8), up+(f(*O[i])-f(*I[i]))*.2); 
    mb.face([f(*p, th*.5) for p in I], [mul(c, .80+.45*p[0]) for p in I], up); mb.face((f(.02, -.045, th*.5+.012), f(.02, .045, th*.5+.012), f(.86, .0, th*.5+.008)), mul(c, .55), up); mb.face([f(*p) for p in O], mul(c, .45), -up); return spare(mb.obj())
def plate(P, n, th=.035, c=PLATE, rust=True, seed=1):
    """An iron plate with nails, flat, its outline P in the world, n = outside."""
    n = V(n).normalized(); P = [V(p) for p in P]; m = sum(P, V())/len(P); mb = MB(); I = [p.lerp(m, .16)+n*th for p in P]; k = len(P)
    for i in range(k): j = (i+1) % k; mb.face((P[i], P[j], I[j], I[i]), mul(c, 1.45 if (P[i]+P[j]-m*2).z > 0 else .9), (P[i]+P[j])/2-m+n*.4)
    mb.face(I, [mix(mul(c, 1.05), "9a6248", .45*(i % 2) if rust else 0) for i in range(k)], n)
    for p in P: nail(mb, p.lerp(m, .30)+n*th, n, .022, mul(SILVER, .9))
    return mb.obj()
def bird(fly=False, sweep=0):
    """{part: (its pieces, its joint)} of the raven of crooked wood and iron, in its own frame. fly = wings spread, legs drawn up."""
    G = {}; Z = .92 if not fly else 0.0; dz = UP*(Z-.92); K = [(-1.05, .20, .19, .84), (-.62, .40, .36, .88), (-.10, .56, .47, .92), (.42, .52, .46, .98), (.80, .38, .37, 1.08), (1.08, .28, .29, 1.20)]          # x, half width, half height, height of its middle
    X = np.linspace(0, 1, len(K)); at = lambda t: [float(np.interp(t, X, [k[i] for k in K])) for i in range(4)]; ARC = math.radians(290)
    def P(u, t): x, a, b, z = at(t); q = (u-.5)*ARC; return V((x, -math.sin(q)*a, z+math.cos(q)*b))+dz
    b = [slates(P, 7, 7, 3, QUILLS+OLD[:1], .055, .22, .12)]; mb = MB(); c0 = P(.5, 0)*.5+P(0, 0)*.25+P(1, 0)*.25; mb.face([P(i/8, 0) for i in range(9)], QUILLS[2], (-1, 0, 0)); b.append(mb.obj())
    b += [plate([(.10+.36*c_, s*(.50+.0*c_)-s*.12*(e > 0), 1.16+e*.16+.0) for c_, e in ((-.8, -1), (.8, -1), (1, .4), (.3, 1.1), (-.7, 1))], (0, s, .75), seed=s) for s in (1, -1)] if False else []
    G["Bird"] = (b, V((0, 0, Z)))
    # ---- the tail: five long planks
    r = V((-.98, 0, .88))+dz; b = [quill(1.50-.10*abs(i), .44, r+V((.05, -.11*i, -.02*abs(i)+.015*(i % 2))), (-1, -.20*i, -.17-.02*abs(i)), (0, -.10*i, 1), QUILLS[(i+2) % 4] if i != 1 else OLD[0], bend=.08, cut=.1*i, seed=i+9) for i in (-2, 2, -1, 1, 0)]; b.append(plate([r+V(p) for p in ((.12, .22, .10), (-.30, .27, .03), (-.42, 0, .06), (-.30, -.27, .03), (.12, -.22, .10))], (-.2, 0, 1), .05)); G["Tail"] = (b, r)
    # ---- the wings: shoulder > wrist > tip, planks in two rows, iron over the joints
    for s, n in ((1, "L"), (-1, "R")):
        S = V((.34, s*.42, 1.16)); W = V((-.36, s*1.72, 1.34)); T = V((-1.62, s*3.20, .62)); a = V((-.5, s*.866, 0)); back = V((-.866, -s*.5, 0)); U = V((-.05, s*.10, 1)); q = []
        for i in range(5): t = (i+.35)/5; q.append(quill(1.12+.05*i, .46, S.lerp(W, t)-UP*(.05+.02*(i % 2)), back+a*(.10+.10*i)-UP*.26, U, QUILLS[(i*3) % 4], bend=.10, cut=s*.1, seed=i+20))
        for i in range(4): t = (i+.5)/4; q.append(quill(.72, .46, S.lerp(W, t)-back*.05+UP*(.05+.015*(i % 2)), back+a*(.15+.12*i)-UP*.16, U, QUILLS[(i+1) % 4] if i != 2 else OLD[1], tip=.4, seed=i+30))
        q += [tube([S-a*.1-back*.10, S.lerp(W, .5)+UP*.05-back*.10, W-back*.08], [.12, .10, .10], lit(WOOD, 1.35, .8), 6)]; pl = lambda c, r, up, k=1.0: plate([c+a*x*r*k-back*y*r+UP*(-.02*abs(x)) for x, y in ((-1.1, -.75), (1.0, -.9), (1.25, .35), (.2, .75), (-1.0, .55))], up, .06, seed=3); q.append(pl(S+UP*.14+a*.22, .34, U, 1.2))
        T = V((-1.42, s*2.86, .84)); O = []
        for i in range(7): f = i/6; O.append(quill(1.14+.46*f, .44-.06*f, W.lerp(T, .04+.94*f)-UP*(.05-.012*i), a*(.26+.86*f)+back*(1-.93*f)-UP*(.24+.10*f), U, QUILLS[(i*3+1) % 4] if i != 2 else OLD[0], bend=.10, cut=s*.12, seed=i+40))
        for i in range(5): f = i/4; O.append(quill(.74+.10*f, .44-.06*f, W.lerp(T, .06+.90*f)-back*.05+UP*(.05+.01*i), a*(.30+.80*f)+back*(1-.85*f)-UP*(.18+.10*f), U, QUILLS[(i+2) % 4], tip=.4, seed=i+50))
        O += [tube([W-back*.08, W.lerp(T, .55)+UP*.04-back*.10, T-back*.04], [.10, .075, .04], lit(WOOD, 1.35, .8), 6), pl(W+UP*.12+a*.05, .32, U+a*.12, 1.15)]
        if fly: m = rot(-s*34, "Z"); f = lambda v, S=S, m=m: S+m @ (v-S)+dz; crook(q, f); crook(O, f); S, W = f(S), f(W)
        G["Wing"+n] = (q, S); G["Tip"+n] = (O, W)
    # ---- the head: a planked skull, iron brows, the beak in two halves, eyes of pale light
    N = V((.98, 0, 1.20)); H = V((1.40, 0, 1.36)); K2 = [(1.00, .27, .29, 1.22), (1.22, .30, .31, 1.32), (1.46, .29, .29, 1.36), (1.66, .20, .21, 1.33)]; X2 = np.linspace(0, 1, 4); at2 = lambda t: [float(np.interp(t, X2, [k[i] for k in K2])) for i in range(4)]
    def P2(u, t): x, a, b, z = at2(t); q = (u-.5)*math.radians(300); return V((x, -math.sin(q)*a, z+math.cos(q)*b))
    b = [slates(P2, 4, 6, 7, QUILLS, .045, .2, .1)]; B = [(1.58, .20, 1.50, 1.24), (1.86, .155, 1.50, 1.20), (2.14, .105, 1.38, 1.13), (2.36, .055, 1.18, 1.02), (2.50, .004, .92, .91)]; mb = MB()
    for (x0, w0, t0, l0), (x1, w1, t1, l1) in zip(B, B[1:]):
        for s in (1, -1): mb.face([(x0, 0, t0), (x1, 0, t1), (x1, s*w1, (t1+l1*1.4)/2.4), (x0, s*w0, (t0+l0*1.4)/2.4)], [mul(PLATE, 1.55), mul(PLATE, 1.45), mul(PLATE, 1.0), mul(PLATE, 1.05)], (.2, s, .8)); mb.face([(x0, s*w0, (t0+l0*1.4)/2.4), (x1, s*w1, (t1+l1*1.4)/2.4), (x1, s*w1*.8, l1), (x0, s*w0*.8, l0)], [mul(PLATE, .85), mul(PLATE, .8), mul(PLATE, .6), mul(PLATE, .6)], (0, s, -.1))
    b.append(mb.obj()); b += [plate([(1.30, s*.27, 1.62), (1.62, s*.26, 1.53), (1.74, s*.20, 1.46), (1.62, s*.10, 1.60), (1.34, s*.12, 1.70)], (.15, s*.55, .9), .05, seed=s) for s in (1, -1)]+[quill(.42, .20, V((1.12, y, 1.58)), (-1, y*1.5, .22+.1*(y == 0)), (.2, 0, 1), QUILLS[i], tip=.5, seed=60+i) for i, y in enumerate((-.14, .14, 0))]
    e = MB(); L2 = []
    for s in (1, -1): c = V((1.60, s*.262, 1.44)); n = V((.35, s, .25)).normalized(); x = n.cross(UP).normalized(); u = x.cross(n); e.face([c+x*p+u*q for p, q in ((-.10*s, -.02), (0, -.065), (.10*s, -.03), (.09*s, .045), (-.02*s, .055))], "ice", n)
    b2 = MB(); b2.face([(1.50, .13, 1.235), (1.50, -.13, 1.235), (2.02, -.06, 1.08), (2.16, 0, 1.02), (2.02, .06, 1.08)], mul(PLATE, .7), (0, 0, 1)); [b2.face([(1.50, s*.13, 1.235), (2.02, s*.06, 1.08), (2.02, 0, 1.0), (1.50, 0, 1.10)], mul(PLATE, .75), (0, s, -1)) for s in (1, -1)]; [b2.face([(2.02, s*.06, 1.08), (2.16, 0, 1.02), (2.02, 0, 1.0)], mul(PLATE, .75), (.5, s, -1)) for s in (1, -1)]
    hd = lambda v: BIG(v)+dz; G["Skull"] = (crook(b, hd), hd(N)); G["Eyes"] = (crook([e.obj("glow_frost")], hd), hd(V((1.60, 0, 1.44)))); G["Jaw"] = (crook([b2.obj()], hd), hd(V((1.50, 0, 1.2)))); return G
def legs(fly=False):
    b = []
    for s in (1, -1):
        h, k, f = V((-.05, s*.26, .62)), V((-.20, s*.32, .40)), V((.10, s*.34, TOP+.06))
        if fly: h, k, f = V((-.15, s*.24, -.32)), V((-.55, s*.26, -.42)), V((-.90, s*.26, -.34))
        b += [tube([h, k, f], [.13, .07, .06], lit(OLD[0], 1.35, .85), 6), ball(.085, k, PLATE, detail=1)]
        for a in (-38, 0, 38, 180): d = V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))*(-.6 if fly else 1); l = .34 if a != 180 else .22; b += [tube([f, f+d*l*.55+UP*.05, f+d*l-UP*.03], [.055, .045, .035], lit(OLD[1], 1.3, .8), 5), aim(cone(.040, .13, (0, 0, 0), mul(PLATE, 1.3), 4, bevel=0), f+d*(l-.02)-UP*.02, d-UP*.35)]
    return b
def about(L, T, step=1):
    """Keys for a joint that turns about several axes at once: L = [(axis, keys of the angle), ...], the first one outermost."""
    out = []; last = None; n = round(T*FPS)
    for f in list(range(0, n, step))+[n]:
        M = Matrix.Identity(3)
        for ax, K in L: M = M @ Matrix.Rotation(math.radians(float(smooth(K, f/FPS)[0])), 3, V(ax))
        last = M.to_euler("XYZ", last) if last else M.to_euler("XYZ"); out.append((f/FPS, [math.degrees(a) for a in last]))
    return out
TREE3 = dict(Tail="Bird", WingL="Bird", WingR="Bird", TipL="WingL", TipR="WingR", Skull="Bird", Eyes="Skull", Jaw="Skull", Legs="Bird")
def hang(G, at, ang, base):
    O = {}; Q = rot(ang, "Z")
    for n in ["Bird"]+[n for n in TREE3 if n in G]: L, j = G[n]; O[n] = pivot(join(put(L, at, (0, 0, ang)), n), V(at)+Q @ j); parent(O[n], O[TREE3[n]] if n in TREE3 else base)
    return O
def old_raven():
    foot = slate_foot("old_raven", lambda x, y: x > 1.6); lo = lambda L: put(L, AT3, (0, 0, -30)); w3 = lambda p: AT3+rot(-30, "Z") @ V(p); R = random.Random(4); H = []
    # ---- the nest under it: crooked branches, and what it has carried home
    for i in range(26): a = 360*i/26+R.uniform(-8, 8); r = R.uniform(.52, .70); p = hx(r, a, TOP+R.uniform(.02, .17)); d = hx(1, a+90+R.uniform(-28, 28)); l = R.uniform(.24, .36); q = R.uniform(.025, .042); H.append(tube([p-d*l, p+UP*R.uniform(.02, .06), p+d*l+UP*R.uniform(-.05, .05)], [q*.6, q, q*.5], lit(R.choice((WOOD, WOODD, WOODL, OLD[1])), 1.3, .8), 4))
    H.append(lathe([(.62, TOP-.02), (.55, TOP+.08), (.2, TOP+.05), (0, TOP+.05)], color=WOODD, sides=12, bevel=0)); H += coins((.52, -.40, TOP+.10), .17, .12, 9, 5, big=.05)
    H += [place(lathe([(.10, 0), (.115, .05), (.10, .05), (.09, .01), (0, .01)], color=lit("e6b84a", 1.2, .8), sides=9, bevel=0), (.24, -.60, TOP+.16), (22, -18, 0))]+[aim(cone(.030, .07, (0, 0, 0), "e6b84a", 4, bevel=0), V((.24, -.60, TOP+.20))+hx(.10, 60*i), UP) for i in range(6)]          # a small crown nobody has come back for
    # posts under the wing tips and the tail: here it rests its old bones
    for x, y, z in ((-1.55, 2.72, .62), (-1.55, -2.72, .62), (-1.92, 0, .46)): H += [rail((x-.10, y-.10, TOP-.02), (x+.04, y+.04, z), .09, .09, WOODD, x), rail((x+.12, y+.10, TOP-.02), (x-.04, y-.04, z), .09, .09, WOOD, y), hewn(.40, .32, .10, (x, y, TOP-.03), "8b90a6", (0, 0, 30*y), seed=int(y*7))]
    for x, y, c, t in ((-.16, .12, SILVERD, 14), (.14, -.05, "7d7896", -18), (-.06, -.22, SILVERD, 32)): H.append(place(lathe([(0, 0), (.085, .03), (.115, .10), (.095, .19), (.05, .25), (0, .27)], color=lambda p, n, c=c: mul(c, .85+.45*max(0, n.z)), sides=8, bevel=0), (x, y, TOP+.05), (t, t*.6, 0)))          # iron eggs: one sees them when it is out
    base = strip_down(join(lo(H), "Base"), -.8); G = bird(); G["Legs"] = (legs(), V((-.05, 0, .62))); O = hang(G, AT3, -30, base); idle, fire, leave, land = {}, {}, {}, {}; F = rot(-30, "Z"); fwd, side = F @ V((1, 0, 0)), F @ V((0, 1, 0)); T = 3.6; TL, TN = 1.6, .9
    HX = {s: F @ V((.866, s*.5, 0)) for s in (1, -1)}
    BEAT = [(0, 0), (.45, 2), (.62, 14), (.92, 52), (1.10, -26), (1.30, 40), (1.46, -30), (TL, -20)]; TIPS = [(0, 0), (.62, -6), (.92, 10), (1.02, 34), (1.10, 16), (1.20, -24), (1.30, 0), (1.38, 34), (1.46, 14), (TL, 10)]; SW = [(0, 0), (.62, 0), (.92, 30), (TL, 34)]
    BL = [(0, 50), (.14, 26), (.30, 48), (.44, -8), (.60, 34), (.76, 4), (TN, 0)]; TPL = [(0, 0), (.14, 26), (.30, -14), (.44, 24), (.62, -10), (.76, 6), (TN, 0)]; SL = [(0, 34), (.5, 30), (TN, 0)]
    UPW = [(0, (0, 0, 0)), (.45, (0, 0, .05)), (.86, (-.10, 0, -.16)), (1.02, (.10, 0, .10)), (1.24, (1.3, 0, 1.3)), (1.44, (3.6, 0, 3.0)), (TL, (6.2, 0, 4.6))]; DNW = [(0, (-4.4, 0, 3.4)), (.30, (-1.5, 0, 1.2)), (.52, (-.15, 0, .16)), (.62, (0, 0, -.12)), (.76, (0, 0, .02)), (TN, (0, 0, 0))]
    PIT = [(0, 0), (.45, 4), (.86, -10), (1.02, 14), (1.24, 24), (TL, 20)]; PDN = [(0, -6), (.30, 16), (.52, 14), (.66, -4), (TN, 0)]          # + = beak up
    glue = lambda A, B: [k for k in A]+[(TL+.001, A[-1][1])]+[(T-TN-.001, B[0][1])]+[(T-TN+t, v) for t, v in B]
    def moves(K, D, keys):
        up_, pit, beat, tips, sw, lost = keys; loc = [(f/FPS, F @ V(smooth(up_, f/FPS))) for f in range(round(D*FPS)+1)]; K[O["Bird"]] = {"loc": loc, "rot": about([(-side, pit)], D), "scale": [(t, .001 if lost and lost[0] < t < lost[1] else 1) for t, _ in loc]}
        for s, n in ((1, "L"), (-1, "R")): K[O["Wing"+n]] = {"rot": about([(HX[s], [(t, s*a) for t, a in beat]), (UP, [(t, -s*a) for t, a in sw])], D)}; K[O["Tip"+n]] = {"rot": about([(HX[s], [(t, s*a) for t, a in tips])], D)}
    moves(fire, T, (glue(UPW, DNW), glue(PIT, PDN), glue(BEAT, BL), glue(TIPS, TPL), glue(SW, SL), (1.52, T-TN+.02))); moves(leave, TL, (UPW, PIT, BEAT, TIPS, SW, (1.55, 9))); moves(land, TN, (DNW, PDN, BL, TPL, SL, None))
    HEAD = [(0, 0), (.22, 5), (.40, 30), (.62, 34), (.86, 6), (1.10, -4), (TL, -8)]; HD2 = [(0, -8), (.5, 0), (.62, -12), (.76, 6), (TN, 0)]; JAW = [(0, 0), (.32, 0), (.42, 26), (.62, 28), (.74, 2), (TL, 0)]; EY = [(0, .45), (.10, .45), (.22, 1.35), (TL, 1.35)]; EY2 = [(0, 1.35), (.66, 1.35), (.86, .45), (TN, .45)]; ZERO = [(0, 0), (TN, 0)]
    yw = [(0, 0), (.22, 16), (.40, 0), (TL, 0)]; LG = [(0, 0), (1.04, 0), (1.36, 58), (TL, 64)]; LG2 = [(0, 64), (.28, -24), (.50, -6), (.62, 0), (TN, 0)]          # legs trail behind in the air, reach ahead to land
    for K, D, g in ((fire, T, glue(LG, LG2)), (leave, TL, LG), (land, TN, LG2)): K[O["Legs"]] = {"rot": about([(side, g)], D)}
    for K, D, h, j, e, y in ((fire, T, glue(HEAD, HD2), glue(JAW, ZERO), glue(EY, EY2), glue(yw, ZERO)), (leave, TL, HEAD, JAW, EY, yw), (land, TN, HD2, ZERO, EY2, ZERO)):
        K[O["Skull"]] = {"rot": about([(UP, y), (-side, h)], D)}; K[O["Jaw"]] = {"rot": about([(side, j)], D)}; K[O["Eyes"]] = {"scale": [(f/FPS, (1, 1, float(smooth(e, f/FPS)[0]))) for f in range(round(D*FPS)+1)]}
    K = fire; K[O["Tail"]] = {"rot": about([(-side, [(0, 0), (.6, 8), (.9, -14), (1.1, 12), (TL, 0), (T-TN, 0), (T-TN+.35, -16), (T-.2, 5), (T, 0)])], T)}
    br = lambda a, ph=0: [(TI*k/12, a*math.sin(2*math.pi*k/12+ph)-a*math.sin(ph)) for k in range(13)]          # it sleeps: it breathes, one eye open by a crack
    idle[O["Bird"]] = {"loc": [(t, UP*v) for t, v in br(.022)]}; idle[O["Eyes"]] = {"scale": [(0, (1, 1, .45)), (1.9, (1, 1, .45)), (2.1, (1, 1, .85)), (2.9, (1, 1, .85)), (3.1, (1, 1, .45)), (TI, (1, 1, .45))]}; idle[O["Skull"]] = {"rot": about([(UP, [(0, 0), (1.9, 0), (2.2, -9), (2.9, -9), (3.3, 0), (TI, 0)]), (-side, br(2.2))], TI)}; idle[O["Tail"]] = {"rot": about([(-side, br(2.0, 1))], TI)}
    for s, n in ((1, "L"), (-1, "R")): idle[O["Wing"+n]] = {"rot": about([(HX[s], [(t, s*v) for t, v in br(1.6)])], TI)}; idle[O["Tip"+n]] = {"rot": about([(HX[s], [(t, s*v) for t, v in br(1.4, -.8)])], TI)}
    empty("Muzzle", w3((.9, 0, 1.0)), base); pn, kp = pennant((-1.13, -.07, 1.22), .50, .20, 3, base, T=TI, c=VIOLET, trim=SILVER, ang=205)          # a flag by the nest: it stays while the bird is away
    idle.update(kp); fire.update({o: {"rot": [(T*k/8, v) for k, (_, v) in enumerate(kp[o]["rot"])]} for o in kp}); pole = join([tube([(-1.13, -.07, .08), (-1.13, -.07, 1.36)], [.034, .024], lit(WOOD), 5), ball(.045, (-1.13, -.07, 1.37), SILVER, detail=1, kind="metal")], "Pole"); parent(pole, base)
    # ---- level 2: iron on its breast and back, a chain with a stolen coin. level 3: a silver crown, for who would tell it no
    L = []
    for x, w, z in ((-.66, .34, 1.30), (-.24, .44, 1.45), (.20, .46, 1.50), (.62, .36, 1.51)): L.append(plate([(x-.20, -w*.55, z-.10), (x+.18, -w*.62, z-.08), (x+.26, 0, z+.02), (x+.18, w*.62, z-.08), (x-.20, w*.55, z-.10), (x-.28, 0, z+.02)], (-.08, 0, 1), .06, seed=int(x*9))); L.append(aim(cone(.075, .26, (0, 0, 0), lambda p, n: mul(PLATE, 1.35 if n.x < 0 else .95), 4, bevel=0), (x-.02, 0, z+.03), (-.55, 0, 1)))
    N = 14; C_ = [V((.90+.10*math.cos(math.radians(360*i/N)), .43*math.sin(math.radians(360*i/N)), 1.13+.44*math.cos(math.radians(360*i/N)))) for i in range(N+1)]; L += [tube([a.lerp(b, .08), a.lerp(b, .92)], [.040, .040], mul(PLATE, 1.25 if i % 2 else .85), 5) for i, (a, b) in enumerate(zip(C_, C_[1:]))]; lv = join(lo(L), "Lv2"); parent(lv, O["Bird"])
    p = V((1.36, 0, 1.63)); L = [lathe([(.200, 0), (.225, .10), (.205, .10), (.185, .02)], color=lit(SILVER, 1.25, .85), sides=10, bevel=0)]+[aim(cone(.060, .19, (0, 0, 0), lit(SILVER, 1.3, .9), 4, bevel=0), hx(.212, 72*i, .08), hx(.25, 72*i, 1)) for i in range(5)]+[ball(.036, hx(.262, 72*i, .275), VIOLETL, detail=1) for i in range(5)]+[ball(.045, hx(.218, 72*i+36, .055), VIOLET, detail=1) for i in range(5)]; lv3 = join(lo(crook(put(L, p, (6, 4, 0), 1.12), BIG)), "Lv3"); parent(lv3, O["Skull"])
    out(idle, fire, dict(leave=(TL, leave), land=(TN, land)), T, "old_raven", foot)
def raven_flight():
    """proj_old_raven: the raven on its way over the road, looking along +Y, its breast at the origin."""
    base = empty("Flight"); G = bird(True); G["Bird"][0].extend(legs(True)); O = hang(G, (0, 0, 0), 90, base); D = 1.2; k = {}; BT = [(0, 26), (.18, 40), (.46, -26), (.66, -18), (1.0, 14), (D, 26)]; TP = [(0, -8), (.20, 12), (.34, 26), (.52, 6), (.74, -22), (1.0, -16), (D, -8)]
    for s, n in ((1, "L"), (-1, "R")): h = V((-s*.12, 1, 0)).normalized(); k[O["Wing"+n]] = {"rot": about([(h, [(t, s*a) for t, a in BT])], D)}; k[O["Tip"+n]] = {"rot": about([(h, [(t, s*a) for t, a in TP])], D)}
    k[O["Bird"]] = {"loc": [(f/FPS, UP*float(smooth([(0, .02), (.18, -.10), (.50, .16), (.8, .12), (D, .02)], f/FPS)[0])) for f in range(round(D*FPS)+1)], "rot": about([((1, 0, 0), [(0, 0), (.3, -3), (.6, 3), (D, 0)])], D)}; k[O["Skull"]] = {"rot": about([((1, 0, 0), [(0, 0), (.3, 4), (.6, -4), (D, 0)])], D)}; k[O["Tail"]] = {"rot": about([((1, 0, 0), [(0, 0), (.4, -7), (.8, 6), (D, 0)])], D)}
    clip("idle", D, k, loop=True); shade_scene(ao=.35, ground=False); export("towers", "proj_old_raven")
def iron_feather():
    b = [quill(.95, .24, (0, -.45, 0), (0, 1, 0), UP, "59607a", .05, .42, seed=2), quill(.95, .24, (0, -.45, 0), (0, 1, 0), -UP, "59607a", .05, .42, seed=2), tube([(0, -.62, 0), (0, -.30, 0)], [.022, .030], PLATE, 5), aim(cone(.045, .22, (0, 0, 0), mul(PLATE, 1.35), 4, bevel=0), (0, .40, 0), (0, 1, 0))]; join(b, "Feather"); shade_scene(ao=.2, ground=False); export("towers", "proj_iron_feather")
def old_raven_trim(T):
    lo = lambda L: put(L, AT3, (0, 0, -30)); m = {}
    # A1: silver blades on the ends of the wings
    for s, n in ((1, "L"), (-1, "R")):
        W = V((-.36, s*1.72, 1.34)); T_ = V((-1.62, s*3.20, .62)); a = V((-.5, s*.866, 0)); back = V((-.866, -s*.5, 0)); b = []
        T_ = V((-1.42, s*2.86, .84))
        for i in range(7): f = i/6; L = 1.14+.46*f; d = (a*(.26+.86*f)+back*(1-.93*f)-UP*(.24+.10*f)).normalized(); p = W.lerp(T_, .04+.94*f)-UP*(.05-.012*i); b.append(quill(.66, .36-.05*f, p+d*(L-.50)-UP*(.10*((L-.3)/L)**2-.055), d-UP*.10, (-.05, s*.10, 1), "b4bdcf", .05, .5, cut=s*.12, seed=i+40))
        m["A1_Tip"+n] = lo(b)
    # B1: sheaves of spare feathers strapped to its back
    b = []
    for s in (1, -1):
        c = V((-.30, s*.40, 1.46)); d = V((-.75, s*.28, .62)).normalized()
        for i in range(5): b.append(quill(.86, .17, c+V((.03*i, s*.05*(i-2), .02*(i % 2))), d+V((0, .12*(i-2), .05*(i % 3))), V((.6, s*.2, .7)), ("7d86a0", QUILLS[1], "8b94ae", QUILLS[3], "7d86a0")[i], .035, .4, seed=i))
        b.append(strap(c+d*.22, d, .30, .15, .08, "a07a55", (.6, 0, .7), False))
    m["B1_Bird"] = lo(b)
    # A2: brass in the joints of the wings, an oil jug by the nest, still dripping. B2: long torn cloths from the tail
    for s, n in ((1, "L"), (-1, "R")):
        S = V((.34, s*.42, 1.16)); W = V((-.36, s*1.72, 1.34)); wh = lambda p, r: [place(lathe([(r, 0), (r*1.02, .07), (r*.7, .10), (r*.3, .10), (r*.25, .15), (0, .16)], color=lit("d9a441", 1.3, .85), sides=10, bevel=0), p)]; m["A2_Wing"+n] = lo(wh(S+V((-.06, s*.14, .20)), .17)); m["A2_Tip"+n] = lo(wh(W+V((-.02, s*.05, .16)), .15))
    j = V((1.70, -.50, TOP)); b = [lathe([(.15, 0), (.21, .10), (.22, .24), (.14, .38), (.085, .44), (.085, .50), (.11, .53), (0, .53)], color=lit("c08a3a", 1.35, .85), sides=10, bevel=0), tube([(.17, 0, .22), (.32, 0, .40), (.36, 0, .52)], [.045, .03, .022], lit("d9a441", 1.3, .85), 6), tube([(-.10, 0, .46), (-.27, 0, .42), (-.26, 0, .22), (-.20, 0, .14)], [.022]*4, lit("d9a441", 1.3, .85), 5), lathe([(.15, 0), (.11, .012), (0, .014)], (.40, .02, -.012), color=lit("3a2f2a", 2.0, 1.2), sides=8, bevel=0), ball(.030, (.37, 0, .44), "3a2f2a", (1, 1, 1.5), 1)]; m["A2"] = lo(put(b, j, (0, 0, -50), 1.05))
    mb = MB(); R = random.Random(3)
    for i, y in enumerate((-.40, -.14, .13, .38)):
        x0 = -1.52; w = .15; ln = 7; L = (.95, 1.15, 1.05, .85)[i]; c = (VIOLET, VIOLETL, VIOLETD, VIOLET)[i]; P = [V((x0-.10*k-.02*k*k*.2, y*(1+.10*k)+.03*math.sin(k*1.7+i), .84-.02*k-L*.42*(k/ln)**1.5*1.1)) for k in range(ln+1)]
        for k in range(ln):
            q = lambda e, s: P[e]+V((0, s*w*(1-.35*(e/ln)**2), .035*math.sin(e*1.6+s+i))); pts = (q(k, -1), q(k, 1), q(k+1, 1) if k < ln-1 else P[k+1]+V((-.10, .05, -.02)), q(k+1, -1) if k < ln-1 else P[k+1]+V((-.02, -.10, 0))); mb.face(pts, mul(c, 1.15 if k % 2 else .92), (-.3, 0, 1)); mb.face([p-UP*.006 for p in pts], mul(c, .6), (.3, 0, -1))
    m["B2_Tail"] = lo([spare(mb.obj()), rail((-1.50, -.56, .87), (-1.50, .56, .87), .07, .06, WOODL, 3)])
    # A3: an alarm bell on a crooked post beside its ear. B3: a heavy silver beak over the old one
    p = V((2.12, .50, TOP)); b = [hewn(.34, .30, .14, p-UP*.03, "8b90a6", seed=5), tube([p, p+V((.05, .03, .7)), p+V((-.02, .04, 1.45)), p+V((0, -.04, 2.02)), p+V((.0, -.24, 2.14))], [.070, .060, .055, .050, .035], lit(WOOD, 1.35, .85), 6)]; c = p+V((0, -.22, 1.72)); b += [place(lathe([(.23, 0), (.21, .04), (.145, .15), (.13, .27), (.08, .35), (0, .37)], color=lit(SILVERD, 1.35, .85), sides=12, bevel=0), c), ball(.055, c, "iron", detail=1), tube([c+UP*.36, c+UP*.44], [.03, .03], "iron", 5), rope(c-UP*.02, c+V((.02, .02, -.55)), 0, .014, 6)]; m["A3"] = lo(b)
    B = [(1.62, .235, 1.555, 1.27), (1.88, .190, 1.555, 1.21), (2.17, .135, 1.43, 1.13), (2.42, .075, 1.20, .99), (2.60, .004, .86, .85)]; mb = MB(); S_ = "c3cad8"
    for (x0, w0, t0, l0), (x1, w1, t1, l1) in zip(B, B[1:]):
        for s in (1, -1): mb.face([(x0, 0, t0), (x1, 0, t1), (x1, s*w1, (t1+l1*1.4)/2.4), (x0, s*w0, (t0+l0*1.4)/2.4)], [mul(S_, 1.3), mul(S_, 1.3), S_, S_], (.2, s, .8)); mb.face([(x0, s*w0, (t0+l0*1.4)/2.4), (x1, s*w1, (t1+l1*1.4)/2.4), (x1, s*w1*.85, l1), (x0, s*w0*.85, l0)], [mul(S_, .85), mul(S_, .85), mul(S_, .62), mul(S_, .62)], (0, s, -.1))
    rg = [mb.obj()]+[tube([(1.63, s*.24, 1.36), (1.63, s*.17, 1.52), (1.63, 0, 1.575)], [.035, .035, .035], "d9a441", 5) for s in (1, -1)]; [nail(mb, V((0, 0, 0)), UP) for _ in ()]; m["B3_Skull"] = lo(crook(rg, BIG)); return m
# ================================================================ the duelist on the road
def raven_duelist():
    """game/assets/towers/raven_duelist.glb ("man" of the Hiring Hall): clips walk (.72 s) and idle (loops), hit (.6 s, the thrust lands at .30) and die (.9 s), as drill_soldier.glb has them."""
    P, J = raven_parts(coat=VIOLET, vest="b0a890", hat="plume", hatc="34364e", scarf="c9a04e", hands=((-.25, -.06, .27), (.17, .24, .33)), hold=lambda s: rapier((.05, 1, .30), .56) if s > 0 else [])
    lg = P.pop("Legs"); J.update(LegL=V((-.06, .02, .27)), LegR=V((.06, .02, .27))); P["LegL"], P["LegR"] = lg[:4], lg[4:]; O = {}
    for n in ("Body", "LegL", "LegR", "Skull", "ArmL", "ArmR"): O[n] = pivot(join(P[n], n), J[n]); parent(O[n], O["Body"]) if n != "Body" else None
    k = 1.08; A = lambda n, T, K: turns(O[n], 0, K, T, 1); sn = lambda T, a, ph=0, m=1, ax=0: [(T*i/12, tuple(a*math.sin(2*math.pi*m*i/12+ph) if j == ax else 0 for j in range(3))) for i in range(13)]; T = .72
    walk = {O["LegL"]: {"rot": A("LegL", T, sn(T, 34))}, O["LegR"]: {"rot": A("LegR", T, sn(T, -34))}, O["ArmL"]: {"rot": A("ArmL", T, sn(T, -24))}, O["ArmR"]: {"rot": A("ArmR", T, sn(T, 6))}, O["Skull"]: {"rot": A("Skull", T, [(t, (4+5*math.sin(4*math.pi*t/T), 0, 0)) for t in [T*i/12 for i in range(13)]])}, O["Body"]: {"loc": [(T*i/12, (0, 0, -.022*math.cos(4*math.pi*i/12)-.012)) for i in range(13)], "rot": A("Body", T, [(T*i/12, (-7, 3*math.sin(2*math.pi*i/12), 6*math.cos(2*math.pi*i/12))) for i in range(13)])}}
    T2 = .8; atk = {O["Body"]: {"loc": shifts(0, [(0, (0, 0, -.034)), (.22, (0, -.07, -.05)), (.40, (0, .26, -.075)), (.52, (0, .26, -.075)), (T2, (0, 0, -.034))], T2, 1), "rot": A("Body", T2, [(0, (-7, 0, 6)), (.22, (8, 0, -22)), (.40, (-20, 0, 24)), (.52, (-20, 0, 24)), (T2, (-7, 0, 6))])}, O["ArmR"]: {"rot": A("ArmR", T2, [(0, (0, 0, 0)), (.22, (-10, 0, -30)), (.40, (9, 0, 4)), (.52, (8, 0, 4)), (T2, (0, 0, 0))])}, O["ArmL"]: {"rot": A("ArmL", T2, [(0, (0, 0, 0)), (.22, (30, 0, 0)), (.40, (-52, 20, 0)), (.52, (-50, 20, 0)), (T2, (0, 0, 0))])},
        O["LegR"]: {"rot": A("LegR", T2, [(0, (0, 0, 0)), (.22, (-10, 0, 0)), (.40, (52, 0, 0)), (.52, (52, 0, 0)), (T2, (0, 0, 0))])}, O["LegL"]: {"rot": A("LegL", T2, [(0, (0, 0, 0)), (.22, (6, 0, 0)), (.40, (-24, 0, 0)), (.52, (-24, 0, 0)), (T2, (0, 0, 0))])}, O["Skull"]: {"rot": A("Skull", T2, [(0, (4, 0, 0)), (.22, (-4, 0, 18)), (.40, (18, 0, -20)), (.52, (18, 0, -20)), (T2, (4, 0, 0))])}}
    T3 = .9; die = {O["Body"]: {"loc": shifts(0, [(0, (0, 0, -.034)), (.16, (0, -.05, .06)), (.46, (0, -.22, -.13)), (.56, (0, -.24, -.10)), (.66, (0, -.24, -.13)), (T3, (0, -.24, -.13))], T3, 1), "rot": A("Body", T3, [(0, (-7, 0, 6)), (.16, (14, 0, 10)), (.46, (84, 0, 16)), (.56, (78, 0, 16)), (.66, (84, 0, 16)), (T3, (84, 0, 16))])}, O["ArmL"]: {"rot": A("ArmL", T3, [(0, (0, 0, 0)), (.3, (120, -30, 0)), (.5, (70, -60, 0)), (T3, (70, -60, 0))])}, O["ArmR"]: {"rot": A("ArmR", T3, [(0, (0, 0, 0)), (.3, (70, 30, 0)), (.55, (20, 70, 0)), (T3, (20, 70, 0))])}, O["LegL"]: {"rot": A("LegL", T3, [(0, (0, 0, 0)), (.3, (60, 0, 0)), (.55, (14, 0, 0)), (T3, (14, 0, 0))])}, O["LegR"]: {"rot": A("LegR", T3, [(0, (0, 0, 0)), (.34, (80, 0, 0)), (.62, (24, 0, 0)), (T3, (24, 0, 0))])}, O["Skull"]: {"rot": A("Skull", T3, [(0, (4, 0, 0)), (.2, (20, 0, 0)), (.5, (-24, 0, 14)), (T3, (-18, 0, 20))])}}
    q = lambda K, f: {o: {c: [(i/FPS, l[min(len(l)-1, round(i/f))][1]) for i in range(round((len(l)-1)*f)+1)] for c, l in d.items()} for o, d in K.items()}          # the thrust has to land at .30 s (CONTACT in drill.gd)
    TI = 2.4; stand = {O["Body"]: {"loc": [(TI*i/12, (0, 0, -.034+.010*math.sin(2*math.pi*i/12))) for i in range(13)], "rot": A("Body", TI, [(TI*i/12, (-7, 0, 6+3*math.sin(2*math.pi*i/12))) for i in range(13)])}, O["ArmR"]: {"rot": A("ArmR", TI, [(TI*i/12, (5*math.sin(4*math.pi*i/12), 0, 6*math.sin(2*math.pi*i/12))) for i in range(13)])},
        O["ArmL"]: {"rot": A("ArmL", TI, sn(TI, 4, 1))}, O["Skull"]: {"rot": A("Skull", TI, [(0, (4, 0, 0)), (.5, (4, 0, 0)), (.7, (2, 0, 26)), (1.2, (2, 0, 26)), (1.4, (4, 0, -20)), (1.9, (4, 0, -20)), (2.1, (4, 0, 0)), (TI, (4, 0, 0))])}}
    clip("walk", T, walk, loop=True); clip("idle", TI, stand, loop=True); clip("hit", T2*.75, q(atk, .75)); clip("die", T3, die); shade_scene(ao=.45, reach=.45); O["Body"].name = "Body"; export("towers", "raven_duelist")
    if any(a.startswith("--see") for a in sys.argv):
        cpu(10, 4)
        for i, (c, t) in enumerate((("walk", .18), ("idle", .9), ("hit", .16), ("hit", .30), ("die", .8))): pose(c, t); bpy.context.view_layer.update(); shot("sw6_duelist_%d" % i, (0, .05, .42), 3.4, 40, 30, (320, 300), ground=True)
        pose(None); print("OK pictures raven_duelist")
def toll_coin():
    join([disc(.15, .045, SILVER, 12)], "Coin"); shade_scene(ao=.2, ground=False); export("towers", "proj_toll_coin")
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), ["toll_house", "toll_coin", "hiring_hall", "old_raven", "raven_flight", "iron_feather"])
    for n in only: RND.seed(7); reset(); globals()[n]()
