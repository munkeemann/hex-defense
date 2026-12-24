"""Boiling Oil, the Humans' tower for a cliff edge: a hoarding of oak on a stone ledge, a ladder up its side, on top a man in leather who tips a cauldron of burning oil over the front.
    python art/build.py oil.py                                  the tower
    python art/build.py trim_a.py --only=boiling_oil --check     its six upgrade parts (oil_trim below)
    python art/build.py look.py --out=x "--put=boiling_oil@0,0+3^aba" --anim=fire --times=0,.25,.5,.85,1.2
It never turns (no Head). Parts that move: Pot (on its trunnions), Flame (rides on Pot and stays upright: NotB2 or B2_Flame burn in it), NotA1 (the spout, which the great cauldron replaces), Man, Arms, Pole. Muzzle = the lip when the pot is tipped, at .50 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big
import units as U, engines_parts as EP
M = dict(c="f7f2e8", low="marble_shade"); OAK, OAKD, OAKL = "84572f", "5f3d23", "b9854f"
S0, D = .62, 1.0          # top of the stone ledge, top of the deck
R0 = .80                  # corner radius of the deck: a smaller hexagon in the hexagon
P = V((0, .58, 1.44)); RP = .40; TIP = -66          # the trunnions, the pot's radius, how far it tips
K = 1.16; HIP = V((0, -.31, D+.25*K)); SH = V((0, -.31, D+.51*K)); HX = .15          # the man: size, hip, shoulders; the side on which he holds the pole
LEATHER, HIDE = "5c3820", "c08a50"
IRON = lambda p, n: mul("3c3e48", 1.7 if n.z > .55 else 1.1 if n.z > .1 else .75)
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
def put(L, at=(0, 0, 0), rot=(0, 0, 0), k=1.0): return [place(o, at, rot, k if isinstance(k, tuple) else (k,)*3) for o in L if o]
def half(y, r=R0): return min(r-abs(y)/3**.5, r)          # half the width of the deck at y
def rx(v, a): return Matrix.Rotation(math.radians(a), 3, "X") @ V(v)
def joint_(L, name, at, par=None):
    o = join([x for x in L if x], name); pivot(o, at); return parent(o, par) if par else o
def flames(r, h, seed=1, blue=False):
    """A crown of tongues round one tall one, standing on z=0, r wide."""
    a, b, c = ("glow_magic", "glow_mana", "glow_frost") if blue else ("glow_fire", "glow_ember", "glow_window"); F = [EP.flame((0, .02, 0), UP, r*.50, h, .22, a, 7, seed), EP.flame((.03, -.05, .02), UP, r*.30, h*.62, .28, c, 6, seed+4)]
    for i in range(6): t = 60*i+17; F.append(EP.flame(hx(r*.62, t), hx(.22, t)+UP, r*.29, h*(.50+.16*(i % 3)), .30, b if i % 3 == 1 else a, 5, seed+i+9))
    return F
def pales(u0, u1, n, h, v, z, seed=1):
    """A low breastwork of pointed oak pales along X, facing +Y at y = v."""
    R = random.Random(seed); b = []; w = (u1-u0)/n
    for i in range(n):
        u = u0+w*(i+.5); H = h+R.uniform(-.02, .02); c = tone(R.choice((OAKL, "a87746", "9a6a3c")), .10, .7, R); a = w/2-.004
        b.append(cprism([(-a, 0), (a, 0), (a, H-.05), (R.uniform(-.012, .012), H), (-a, H-.05)], .055, (u, v+R.uniform(-.005, .005), z), lambda p, q, c=c: mul(c, 1.4 if q.z > .3 else .95 if abs(q.y) > .8 else .62)))
    return b+[beam((u0-.02, v-.045, z+h*.52), (u1+.02, v-.045, z+h*.52), .045, .05, OAKD, cuts=1, rings=False, seed=seed)]
def oiler():
    """The man in leather, sitting, feet toward +Y, .80 tall if he stood. Returns (what sits still: legs, what leans: the rest). His back is what the player sees: apron straps, a red neckerchief."""
    N = 10; mb = MB(); H = [(.20, .128), (.29, .138), (.42, .158), (.52, .140), (.585, .075)]; G = [[V((math.cos(2*math.pi*i/N)*r, math.sin(2*math.pi*i/N)*r*.80, z)) for i in range(N)] for z, r in H]
    for j in range(len(G)-1):
        for i in range(N): q = (i+1) % N; mb.face((G[j][i], G[j][q], G[j+1][q], G[j+1][i]), [mul(LEATHER, (1.25 if a % 2 else .88)*(.85+.09*j)) for a in (i, q, q, i)])
    t = [spare(mb.obj()), place(lathe([(.150, .255), (.160, .265), (.160, .310), (.150, .320)], color="3c2616", sides=N, bevel=0), scale=(1, .82, 1)), cbox((.055, .02, .05), (0, .128, .262), "iron", ch=.008, kind="metal")]
    for s in (-1, 1): t.append(tube([(s*.10, -.105, .30), (s*.02, -.130, .42), (-s*.075, -.112, .535), (-s*.085, -.01, .595), (-s*.075, .09, .54)], [.020]*5, HIDE, 4))          # the straps cross on his back
    t += [U.bx((.21, .02, .26), (0, .128, .27), HIDE, (-4, 0, 0), .006, (.8, 1)), place(torus(.088, .030, color="b3222e", seg=10, sides=5, kind="vc"), (0, 0, .592), (-6, 0, 0)), cone(.055, .11, (0, -.095, .50), "b3222e", 4, bevel=0)]
    t += [ball(.082, (0, .008, .685), "skin", (.95, .95, 1.05), 1), U.bx((.024, .03, .03), (0, .085, .665), mix("skin", "d9765a", .4), bevel=0), ball(.055, (0, .055, .635), "hair", (1.1, .8, .8), 1)]
    t += [lathe([(.092, .685), (.103, .700), (.096, .755), (.060, .795), (0, .808)], color=lambda p, n: mul("5a371f", 1.45 if n.z > .55 else 1.0), sides=9, bevel=0)]+[U.bx((.022, .085, .11), (s*.088, -.012, .605), "5a371f", bevel=0) for s in (-1, 1)]
    t += [tube([(-.088, .055, .712), (0, .102, .716), (.088, .055, .712)], [.014, .016, .014], "3c2616", 4)]
    g = [lathe([(.165, 0), (.180, .09), (.172, .17), (.200, .175), (.205, .205), (0, .205)], color=lambda p, n: mul("e6c08a" if n.z > .7 else OAK, 1.0), sides=10, bevel=0)]
    for s in (-1, 1): g += [tube([(s*.070, -.02, .245), (s*.105, .20, .265), (s*.105, .245, .225)], [.078, .066, .055], "4d3a30", 6), tube([(s*.105, .235, .245), (s*.105, .225, .05)], [.058, .048], "4d3a30", 6), U.bx((.10, .175, .08), (s*.105, .255, 0), "3a2517", bevel=.018, taper=(.85, .8))]
    g.append(U.bx((.25, .24, .022), (0, .115, .305), HIDE, (4, 0, 0), .006))          # the apron over his knees
    return g, t
def sleeve(sh, el, ha):
    """A blue sleeve, a long leather glove."""
    sh, el, ha = V(sh), V(el), V(ha); w = el.lerp(ha, .30); return [ball(.062, sh, "royal", (1, 1, 1), 1), tube([sh, el, w], [.058, .052, .045], lambda p, n: mul("royal", 1.2 if n.z > .3 else .9), 6), tube([w-(ha-w)*.05, w.lerp(ha, .4), ha], [.062, .048, .044], "4a2d19", 6), ball(.053, ha, "4a2d19", (1, 1.15, 1), 1)]
def boiling_oil():
    foot = pave("dot"); b = []; idle, fire = {}, {}; T, TI = 1.6, 2.4; fire_at = lambda a, b_, t: (lambda x: x*x*(3-2*x))(max(0, min(1, (t-a)/(b_-a))))
    # ---- the ledge: cream stone in the shape of the hexagon, a lit slit to the back
    q6 = lambda r: [tuple(hx(r, 60*k)[:2]) for k in range(6)]; b.append(ring_wall(q6(.745), q6(.715), TOP-.02, S0, 2, .30, 5, depth=.034, bevel=.02, **M)); sk = Skin(b)
    b += [against(window(.10, .24, seed=i), sk.at(a, .27)) for i, a in enumerate((270, 210))]+[crack(sk, sk.at(238, .52), (0, 0, -1), .22, .014, 2)]
    b += [cbox((.80, .30, .05), (0, .50, S0-.012), "6b6460", (-7, 0, 0), ch=.012)]          # a scorched slab under the pot
    # ---- the hoarding: posts on the ledge, sills, struts to the front, the deck
    for a in (180, 240, 300, 0): p = hx(.70, a); b.append(beam((p.x, p.y, S0-.02), (p.x, p.y, D+.36 if a != 0 else D-.02), .105, None, OAK, hx(1, a), 1, False, a))
    for a, e in ((180, 240), (240, 300), (300, 360)): p, q = hx(.71, a, D-.075), hx(.71, e, D-.075); b.append(beam(p, q, .09, .12, OAKD, cuts=2, rings=False, seed=a))
    for a in (210, 270, 330):          # boards close the storey below the deck
        for i in range(5): u = -.28+.14*i; b.append(at_ang(cprism([(-.066, 0), (.066, 0), (.066, .28), (-.066, .28)], .04, (u, 0, 0), tone("8f6238", .14, .8)), .595, a, S0-.01))
    for s in (-1, 1):
        b += [beam((s*.535, -.12, D-.06), (s*.500, .80, D-.06), .13, .13, OAK, cuts=2, seed=s), beam((s*.50, .56, S0-.02), (s*.50, .56, P.z-.06), .125, .15, OAK, (0, 1, 0), 2, False, s+4), beam((s*.50, .60, S0+.02), (s*.50, .77, D-.10), .075, None, OAKD, (1, 0, 0), 0, False, s)]
        b += [cbox((.135, .055, .15), (s*.50, .56+t*.085, P.z-.075), IRON, ch=.012, kind="metal") for t in (-1, 1)]+[strap((s*.50, .56, D+.16), UP, .125, .15, .05, "iron", (0, 1, 0))]          # the fork in which the trunnion lies
    b += [beam((-.56, .765, D-.045), (.56, .765, D-.045), .10, .10, OAKD, cuts=2, seed=9), cbox((.84, .44, .025), (0, .555, D-.115), IRON, (-9, 0, 0), ch=.008, kind="metal")]          # the lip of the hoarding, an iron tray before it
    y = -.655; i = 0
    while y < .17: w = 2*half(y+(.07 if y > 0 else -.07))-.03; b.append(place(plank(w, .128, .045, "dcb27a" if i % 2 else "cda069", 1, 2, i+3), (0, y, D-.045))); y += .136; i += 1
    # ---- the breastwork, open where the ladder arrives and where the pot hangs
    for a, u0, u1, n in ((210, -.33, .33, 6), (270, -.33, .33, 6), (150, -.12, .33, 4), (30, -.33, .12, 4)): b += [at_ang(o, 0, a) for o in pales(u0, u1, n, .27, .655, D-.04, a)]
    b += [place(kite_(), (0, -.735, D+.06), (6, 0, 180))]
    # ---- the ladder up the side
    F = hx(1, 330); S_ = V((-F.y, F.x, 0)); lad = lambda t, s: F*(.815-.125*t)+S_*s*.175+UP*(TOP-.02+(D+.36-TOP)*t)
    for s in (-1, 1): b += [tube([lad(0, s), lad(.5, s), lad(1, s)], [.036, .033, .032], lambda p, n: mul("d0a066", 1.15 if n.z > .1 else .92), 6), lash(lad(.80, s), lad(1, s)-lad(0, s), .034, 2, .02, 7)]
    for i in range(7): t = .10+.118*i; b.append(tube([lad(t, -1.18), lad(t, 1.18)], [.024, .024], lambda p, n: mul("dcae74", 1.2 if n.z > .2 else .85), 5))
    # ---- a lantern on the left back post, the pennon on the front left one
    p = hx(.70, 240, D+.36); b += [tube([p-UP*.04, p+hx(.10, 240, .10), p+hx(.22, 240, .06)], [.018, .016, .013], "iron", 5, "metal"), place(cone(.075, .07, (0, 0, 0), OAKL, 4, bevel=0, spin=.5), p-UP*.005), place(cone(.075, .07, (0, 0, 0), OAKL, 4, bevel=0, spin=.5), hx(.70, 300, D+.355)), place(cone(.075, .07, (0, 0, 0), OAKL, 4, bevel=0, spin=.5), hx(.70, 180, D+.355))]
    ln = lantern(1.25); hk = p+hx(.22, 240, .055); place(ln, hk)
    b += [tube([(-.60, .42, D-.1), (-.60, .42, 2.40)], [.026, .020], lambda p, n: mul(OAKL, 1.1 if n.x < 0 else .85), 6), ball(.042, (-.60, .42, 2.43), "gold", detail=1, kind="metal")]
    legs, top_ = oiler(); at = V((0, HIP.y, D)); b += put(legs, at, k=K)
    base = strip_down(join(b, "Base"), -.8); parent(joint_([ln], "Lantern", hk), base); idle[bpy.data.objects["Lantern"]] = {"rot": [(TI*k/8, (7*math.sin(2*math.pi*k/8), 5*math.sin(2*math.pi*k/8+1), 0)) for k in range(9)]}
    pn, k_ = pennant((-.60, .42, 2.29), .50, .20, 3, base, ang=200); idle.update(k_)
    # ---- the cauldron: black iron, round-bellied, three stub feet, a spout to the front, a bar at the back for the pole
    c = [lathe([(0, -.40), (.18, -.385), (.33, -.28), (RP, -.09), (.395, .05), (.345, .135), (.350, .165), (.425, .195), (.430, .235), (.365, .245), (.340, .20), (.33, .15)], color=lambda p, n: mul("3c3e48", 1.75 if n.z > .6 else (.70+.75*max(0, min(1, (p.z+.4)/.6)))), sides=18, bevel=0, kind="metal"), hoop(RP-.004, -.055, .06, 18, 9, "iron", .014)]
    c += [lathe([(.345, .185), (.24, .197), (0, .20)], color="gold", sides=16, bevel=0, kind="glow_ember")]
    for a in (90, 210, 330): c.append(tube([hx(.22, a, -.34), hx(.27, a, -.45)], [.05, .032], IRON, 5, "metal"))
    for s in (-1, 1): c += [aim(lathe([(.105, 0), (.105, .035), (.055, .05), (.055, .20), (0, .20)], color=IRON, sides=8, bevel=0, kind="metal"), (s*(RP-.02), 0, 0), (s, 0, 0)), tube([(s*.17, -.375, .10), (s*.17, -.475, .115)], [.022, .022], "iron", 5, "metal")]
    c.append(tube([(-.21, -.475, .115), (.21, -.475, .115)], [.024, .024], "6d7080", 6, "metal")); pot = joint_(put(c, P), "Pot", P, base); joint_(put(put(spout_(.20), (0, .33, .195)), P), "NotA1", P, pot)          # the great cauldron has spouts of its own
    FL = P+UP*.19; fl = empty("Flame", FL, pot); joint_(put(flames(.34, .56, 3), FL), "NotB2", FL, fl)
    lip = P+rx((0, .475, .19), TIP); empty("Muzzle", lip, base)
    # ---- the man: he leans in and pushes the bar up with a forked pole
    man = joint_(put(top_, (0, HIP.y, D), k=K), "Man", HIP, base); H = lambda a: P+rx((0, -.475, .115), a); ang = lambda S, h: math.degrees(math.atan2(h.z-S.z, h.y-S.y)); Z0 = -.045; L0 = (H(0)-SH).length
    turn0 = ang(SH, H(0)); w = lambda q: SH+rx(q, turn0); grip = [place(o, SH, (turn0, 0, 0)) for o in sleeve((.185, 0, 0), (.27, .13, -.09), (HX, .20, Z0))+sleeve((-.185, 0, 0), (-.17, .20, -.10), (HX, .335, Z0))]
    arms = joint_(grip, "Arms", SH, man); e = L0-.01; pl = [tube([(HX, e-1.02, Z0), (HX, e-.04, Z0)], [.024, .024], lambda p, n: mul("d9ab70", 1.2 if n.z > .2 else .85), 6), tube([(HX, e-.10, Z0), (HX, e-.02, Z0)], [.032, .034], "iron", 6, "metal")]+[tube([(HX, e-.03, Z0), (HX, e+.0, Z0+s*.045), (HX, e+.06, Z0+s*.05)], [.020, .018, .010], "6d7080", 5, "metal") for s in (-1, 1)]
    pole = joint_([place(o, SH, (turn0, 0, 0)) for o in pl], "Pole", w((HX, .27, Z0)), arms)
    def pot_at(t):          # degrees: a breath back, over by .50, a shake for the last drops, home
        if t <= .10: return 6*fire_at(0, .10, t)
        if t <= .50: return 6+(TIP-6)*((t-.10)/.40)**1.2
        if t <= .87: return TIP+3.5*math.sin((t-.50)/.37*2*math.pi*1.5)*(1-(t-.5)/.37*.5)
        return TIP*(1-fire_at(.87, 1.40, t))+5*math.sin(max(0, (t-1.30)/.30)*math.pi)
    ks = {o: [] for o in ("pot", "man", "arms", "pole", "fr", "fl", "fs")}
    for i in range(0, 49, 2):
        t = i/30; a = pot_at(t) if i < 48 else 0; u = max(0, a/TIP); lean = -30*u+(5*math.sin(math.pi*min(1, t/.2)) if t < .2 else 0); S = HIP+rx(SH-HIP, lean); h = H(a); phi = ang(S, h)
        ks["pot"].append((t, (a, 0, 0))); ks["man"].append((t, (lean, 0, 0))); ks["arms"].append((t, (phi-turn0-lean, 0, 0))); ks["pole"].append((t, rx((0, (h-S).length-L0, 0), turn0)))
        ks["fr"].append((t, (-a*.93, 0, 0))); ks["fl"].append((t, V((0, .20*u, .02*u)))); ks["fs"].append((t, (1-.18*u, 1-.18*u, 1-.30*u+.10*math.sin(t*21)*(1 if 0 < i < 48 else 0))))
    fire[pot] = {"rot": ks["pot"]}; fire[man] = {"rot": ks["man"]}; fire[arms] = {"rot": ks["arms"]}; fire[pole] = {"loc": ks["pole"]}; fire[fl] = {"rot": ks["fr"], "loc": ks["fl"], "scale": ks["fs"]}
    si = lambda k, n=1, ph=0: math.sin(2*math.pi*n*k/16+ph); idle[pot] = {"rot": [(TI*k/16, (1.6*si(k), 0, 0)) for k in range(17)]}; idle[man] = {"rot": [(TI*k/16, (1.5*si(k, 1, 2), 0, 2.5*si(k, 1, .6))) for k in range(17)]}; idle[arms] = {"rot": [(TI*k/16, (-2.0*si(k), 0, 0)) for k in range(17)]}
    idle[fl] = {"scale": [(TI*k/16, (1-.05*si(k, 4), 1-.05*si(k, 4), 1+.13*si(k, 4)+.07*si(k, 3, 1))) for k in range(17)], "rot": [(TI*k/16, (4*si(k, 2), 5*si(k, 3, 2), 9*si(k, 1))) for k in range(17)]}
    # ---- level 2: gold on the posts, blue cloth with the star on the back breastwork. Level 3: a gold crest over the cloth, a second pennon
    L = [place(o, hx(.70, a, D+.35)) for a in (180, 240, 300) for o in (cbox((.15, .15, .05), color="gold", ch=.014, kind="metal"), cone(.088, .13, (0, 0, .05), "gold", 4, bevel=0, kind="metal", spin=.5))]
    L += [at_ang(cloth(.34, .36, seed=a, point=.08), .735, a, D+.20) for a in (210,)]+[at_ang(cbox((.70, .10, .030), color="gold", ch=.010, kind="metal"), .655, a, D+.225) for a in (150,)][:0]
    for s in (-1, 1): L += [hoop_box(s*.50, .56, D+.30), place(cbox((.15, .04, .15), color="gold", ch=.012, kind="metal"), (s*.50, .835, D-.13))]
    lv = joint_(L, "Lv2", (0, 0, 0), base)
    Q = [at_ang(place(crest(.50, .045, .10, 3), (0, 0, 0)), .70, a, D+.225) for a in (210, 270)]+[tube([(.60, .42, D-.1), (.60, .42, 2.20)], [.026, .020], "gold", 6, "metal"), place(star(.10, .035, .03, R2=.07), (.60, .42, 2.28))]
    l3 = joint_(Q, "Lv3", (0, 0, 0), lv); p2, k_ = pennant((.60, .42, 2.10), .44, .17, 3, l3, "Pennon", ang=-20, ph=1.5); idle.update(k_)
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); shade_big(reach=.7, ao=.46)
    n = lambda o: (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(n(c_) for c_ in o.children); print("NOTE boiling_oil", tris(), "triangles; Foot", n(foot), "Lv2+3", n(lv), "Muzzle (Blender)", tuple(round(x, 3) for x in lip)); export("towers", "boiling_oil")
def hoop_box(x, y, z): return strap((x, y, z), UP, .125, .15, .05, "gold", (0, 1, 0))
def kite_():
    """A small blue shield with a gold rim and star, facing +Y, its foot at z=0."""
    O = [(-.13, .25), (0, .27), (.13, .25), (.13, .10), (.075, 0), (0, -.05), (-.075, 0), (-.13, .10)][::-1]; b = [U.stack([(x, z-.11) for x, z in O], [(1, -.012), (1.03, 0), (1.03, .016), (.84, .022), (0, .036)], [OAKD, "gold", "gold", mul("gold", .8), "royal", "royal"], bend=.5), place(star(.075, .027, .016, 4, "gold", R2=.058), (0, .034, .015))]
    return join(put(b, (0, 0, .11)), "shield")
def spout_(l=.2, w=.10, c=None):
    """An open iron channel along +Y from the origin, oil in it."""
    f = MB(); f.face([(-w*.72, 0, .055), (w*.72, 0, .055), (w*.60, l*.94, .055), (-w*.60, l*.94, .055)], "gold", UP)
    return [cprism([(-w, 0), (w, 0), (w*1.35, .115), (w*.95, .115), (w*.70, .035), (-w*.70, .035), (-w*.95, .115), (-w*1.35, .115)], l, (0, l/2, 0), c or IRON, kind="metal"), f.obj("glow_ember")]
# ================================================================ the upgrades (built by trim_a.py, which calls this)
def oil_trim(T):
    m = {}; R = random.Random(5)
    # A1: a great collar on the cauldron, two more spouts beside the first
    A = [lathe([(.405, .08), (.44, .125), (.555, .215), (.575, .26), (.565, .295), (.50, .30), (.455, .26), (.44, .22)], color=lambda p, n: mul("4a4c58", 1.7 if n.z > .55 else .95), sides=20, bevel=0, kind="metal"), hoop(.50, .168, .05, 20, 10, "gold", .035), lathe([(.465, .250), (.365, .254)], color="5a160a", sides=16, bevel=0), lathe([(.37, .252), (.2, .256), (0, .257)], color="gold", sides=16, bevel=0, kind="glow_ember")]
    for a in (-46, 0, 46): A += put(put(spout_(.24, .10), (0, .455, .215)), rot=(0, 0, a))
    m["A1_Pot"] = put(A, P)
    # B1: a winch in an oak frame on the left, its great toothed wheel to the back, the rope to the end of the axle
    C = V((-.47, .07, D+.31)); b = []
    for y in (-.13, .13):
        for s in (-1, 1): b.append(beam((C.x+s*.13, C.y+y, D-.01), (C.x+s*.02, C.y+y, C.z+.05), .055, None, OAKD, (0, 1, 0), 0, False, s+y))
    b += [aim(cyl(.075, .24, color=lambda p, n: mul(ROPE[0] if int(p.z*50) % 2 else ROPE[1], 1.0), sides=10, bevel=0), C-V((0, .12, 0)), (0, 1, 0)), aim(cyl(.030, .46, color="iron", sides=6, bevel=0, kind="metal"), C-V((0, .24, 0)), (0, 1, 0))]
    N = 14; G = []
    for i in range(N):
        a = 2*math.pi*i/N; e = math.pi/N
        for f, r in ((-.95, .165), (-.45, .165), (-.35, .21), (.35, .21)): G.append((r*math.cos(a+e*f), r*math.sin(a+e*f)))
    b.append(place(cprism(G, .05, color=lambda p, n: mul("d3a05c", 1.2 if abs(n.y) > .6 else .8)), C-V((0, .185, 0)))); b += [place(torus(.105, .016, color="gold", seg=12, sides=4), C-V((0, .213, 0)), (90, 0, 0)), aim(lathe([(.045, 0), (.045, .03), (0, .045)], color="iron", sides=8, bevel=0, kind="metal"), C-V((0, .205, 0)), (0, -1, 0))]
    b += [tube([C-V((0, .23, 0)), C+V((.13, -.235, .10))], [.018, .018], "iron", 5, "metal"), tube([C+V((.13, -.225, .10)), C+V((.13, -.285, .10))], [.024, .024], OAKL, 6)]
    q = V((-.50, .635, P.z+.05)); b += [tube([C+V((0, .06, .078)), V((-.50, .42, P.z+.115)), V((-.50, .56, P.z+.105)), q], [.017]*4, ROPE[0], 5), torus(.075, .018, V((-.50, .56, P.z)), ROPE[1], (90, 0, 90), 9, 4, "vc")]
    m["B1"] = b
    # A2: tar: a barrel and a bucket on the right of the deck, black runs from the rim over the belly of the pot
    TAR = lambda p, n: mul("17151b", 2.6 if n.z > .6 else 1.0); b = barrel(.150, .32, (.52, -.02, D)); b += [lathe([(.130, .335), (.06, .355), (0, .358)], (.52, -.02, D), TAR, 10, bevel=0, kind="metal")]
    for a, l in ((250, .10), (205, .20), (290, .22), (330, .08)): p = V((.52, -.02, D)); b.append(tube([p+hx(.115, a, .335), p+hx(.165, a, .325), p+hx(.176, a, .25), p+hx(.172, a, l)], [.028, .030, .020, .028], TAR, 5, "metal"))
    b += [place(lathe([(.16, 0), (.13, .014), (0, .016)], color=TAR, sides=9, bevel=0, kind="metal"), (.45, -.17, D+.002), scale=(1.1, .7, 1)), tube([(.55, .0, D+.30), (.50, -.03, D+.62)], [.018, .018], OAKL, 5)]
    for x, l, q in ((-.40, .30, .030), (-.30, .16, .024), (.05, .22, .028), (.22, .34, .032), (.33, .18, .026)): b.append(tube([(x, .70, D+.012), (x, .80, D+.012), (x, .825, D-.05), (x, .828, D-.05-l*.6), (x, .826, D-.05-l)], [q, q*1.1, q*.9, q*.7, q*1.2], TAR, 5, "metal"))          # and over the lip of the hoarding
    m["A2"] = b
    b = []
    for a, l, w in ((64, -.24, .034), (40, -.05, .028), (118, -.12, .036), (145, -.26, .030), (205, -.10, .034), (238, -.22, .036), (300, -.16, .036), (328, -.27, .030)):
        r = lambda z: float(np.interp(z, (-.40, -.28, -.09, .05, .135, .165, .195), (.12, .345, .418, .413, .37, .40, .44))); Z = [.19, .12, .04]+[.04+(l-.04)*k/3 for k in (1, 2, 3)]; b.append(tube([hx(r(z), a, z) for z in Z], [w, w*.95, w*.8, w*.7, w*.8, w*1.15], TAR, 5, "metal"))
    m["A2_Pot"] = put(b, P)
    # B2: blue flames; on the right of the deck a book of fire on a stone with a glowing rune
    c = V((.50, -.02, D)); m["B2_Pot"] = put([lathe([(.352, .246), (.22, .264), (0, .266)], color="gold", sides=16, bevel=0, kind="glow_mana")], P); m["B2_Flame"] = put(flames(.34, .62, 3, True), P+UP*.19); st = hewn(.24, .20, .26, c="e6e2da", ch=.025, rough=.06, seed=3); g = MB()
    for l in ([(-.045, -.07), (-.045, .07), (.045, .02), (-.045, -.02)], [(.045, .075), (.045, -.07)]):
        for a, d in zip(l, l[1:]): a, d = V((a[0], 0, a[1])), V((d[0], 0, d[1])); s = (d-a).cross(V((0, 1, 0))).normalized()*.011; g.face([q+V((0, -.108, .13)) for q in (a-s, d-s, d+s, a+s)], "ice", (0, -1, 0))
    bk = [cbox((.30, .21, .03), (0, 0, 0), "royal", ch=.008), cbox((.03, .22, .034), (0, 0, -.001), "gold", ch=.006, kind="metal")]
    for s in (-1, 1): bk += [cbox((.125, .18, .035), (s*.069, 0, .026), "f3ead0", (0, s*6, 0), ch=.010)]
    pg = MB()
    for s in (-1, 1): e = V((s*.069, 0, .067)); pg.face([e+V(q) for q in ((0, .055, 0), (.038, 0, 0), (0, -.055, 0), (-.038, 0, 0))], "ice", UP)
    m["B2"] = put([st, g.obj("glow_magic")]+put(bk+[pg.obj("glow_magic")], (0, 0, .30), (22, 0, 0)), c, (0, 0, 12))
    # A3: at the back left split logs in a stack and two jars of oil. B3: there a post with an arm, on its hook a second, smaller cauldron
    b = []; c = V((-.35, -.35, D)); w = V((-.866, -.5, 0)); d = V((-.5, .866, 0))
    for i, (y, z) in enumerate(((-.060, .055), (.060, .055), (-.060, .160), (.060, .160), (-.060, .265), (.060, .265))): l = .25+R.uniform(-.015, .015); b.append(aim(cyl(.058, l, color=lambda p, n: mul("f4d6a4", 1.0) if abs(n.z) > .8 else mul("a8754a", 1.35 if p.x > .02 else .95), sides=6, bevel=0, spin=R.random()), c+w*y-d*l/2+UP*z, d))
    b.append(cbox((.24, .22, .17), (.335, -.455, D), "a8754a", ch=.014)); b += [strap((.335, -.455, D+.085), UP, .24, .22, .04, "iron", (0, 1, 0))]
    for x, y, z, q in ((.335, -.455, .17, .105), (-.365, -.36, .322, .078)): b += [place(o, (x, y, D+z)) for o in jar(q)]
    m["A3"] = b
    W = V((-.600, -.245, D)); u = V((.15, -.225, 0)).normalized(); b = [beam(W-UP*.02, W+UP*1.07, .085, None, OAKD, (0, 1, 0), 1, False, 3), beam(W-u*.07+UP*1.0, W+u*.36+UP*1.0, .07, .08, OAK, cuts=1, rings=True, seed=5), beam(W+UP*.74, W+u*.20+UP*.97, .05, None, OAKD, cuts=0, rings=False), place(cone(.075, .09, (0, 0, 0), OAKL, 4, bevel=0, spin=.5), W+UP*1.05)]
    h = W+u*.27+UP*.95; b += [tube([h+UP*.02, h-UP*.06, h+V((.035, 0, -.10)), h+V((0, 0, -.13)), h+V((-.03, 0, -.105))], [.014, .013, .013, .012, .008], "6d7080", 5, "metal")]; z = h-UP*.40; r = .185
    b += [tube([z+V((r*math.cos(t), 0, .075+.225*math.sin(t))) for t in (0, .5, 1.05, 1.57, 2.09, 2.64, 3.14)], [.013]*7, "6d7080", 5, "metal")]
    b += put([lathe([(0, -.20), (.09, -.19), (.165, -.13), (r+.01, -.03), (.175, .045), (.205, .07), (.205, .095), (.17, .10), (.155, .065)], color=lambda p, n: mul("3c3e48", 1.75 if n.z > .6 else .75+.8*max(0, min(1, (p.z+.2)/.3))), sides=12, bevel=0, kind="metal"), hoop(r+.004, -.03, .035, 12, 0, "gold", .010), lathe([(.165, .075), (.10, .083), (0, .085)], color="gold", sides=10, bevel=0, kind="glow_ember")]+[lathe([(q, .08), (q*.6, .08+q*.5), (0, .08+q*.6)], (x, y, 0), "gold", 6, bevel=0, kind="glow_fire") for x, y, q in ((.05, .03, .045), (-.06, -.02, .038), (.01, -.08, .03))], z)
    m["B3"] = b; return m
def jar(r):
    """A sealed clay jar, a blue wax cloth over its mouth, a wick."""
    return [lathe([(r*.65, 0), (r*1.0, r*.8), (r*1.02, r*1.5), (r*.62, r*2.3), (r*.62, r*2.55)], color=lambda p, n: mul("b5623a", 1.25 if n.z > .3 else .92), sides=9, bevel=0), lathe([(r*.80, r*2.35), (r*.70, r*2.62), (0, r*2.75)], color=lambda p, n: mul("royal", 1.2 if n.z > .5 else .85), sides=9, bevel=0), torus(r*.68, r*.10, (0, 0, r*2.40), ROPE[0], seg=9, sides=3, kind="vc")]
def barrel(r, h, at):
    import trim_a; return trim_a.keg(r, h, V(at), 6)
if __name__ == "__main__": RND.seed(7); reset(); boiling_oil()
