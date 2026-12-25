"""The Red Thane's own seat: a hold of the dwarves that grows with its four ranks, from a smithy behind a ring of raw basalt to a hall in the mountain with a dragon's head over the gate and a burning forge heart on top. And the forge hall he puts up where he comes as an ally.
    python art/build.py castle_thane.py --only=castle [--quick]      game/assets/towers/castle_thane.glb;  --only=seat      seat_thane.glb, the ally's house
    python art/build.py castle_thane.py --only=show_castle,show_seat --show=day,front,night,night_front      all four ranks side by side, read back from the .glb -> art/shots
    python art/ui.py --only=chip_castle_thane_*,card_seat_thane,chip_seat_thane      the pictures for the menus
Every part is, or hangs under, a node R<from>_<to>: it stands from rank <from> to rank <to>. Size, gate (+Y) and seven hexagons are those of art/castle_parts.py; the camera looks down 52 degrees, mostly from BEHIND the gate, so each rank has to read from above and from every side.
Look: art/DWARVES.md. Dark basalt, warm granite in big square blocks, copper roofs with iron ribs, brass, red cloth, forge light."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dwarves as DW
from craft import *
from dwarf_b import *
import craft, kit, shapes, castle_parts as CP, engines_parts as EP
from castle_parts import hx, hex_paving, paving, cull, RW, AP
at_ = lambda c, r, a, z=0.0: V((c[0]+r*math.cos(math.radians(a)), c[1]+r*math.sin(math.radians(a)), z)); O2 = (0, 0)
STONE = "82776f"; CUS = ("a9532e", "93452a", "bd673a", "80392a", "a34a30"); OAK = ("6b5140", "59432f", "7a5d43", "4f3b2e", "806650"); T = 3.2
W_ = dict(c=STONE, low="4c4443", depth=.036, bevel=.022, chip=.14, gap=.008)
P_ = {}; FIRES = []; MOVE = {}
def add(g, *L):
    for x in L: P_.setdefault(g, []).extend([o for o in (x if isinstance(x, (list, tuple)) else [x]) if o])
def safe(f, *a):
    """One broken part does not cost the whole run: it says what went wrong and is left out."""
    try: return f(*a)
    except Exception as e:
        import traceback; print("NOTE FAILED", f.__name__, repr(e)[:200], "|".join(l.strip()[:150] for l in traceback.format_exc().splitlines()[-7:-1]), flush=True); return []
def turn(L, a, r=0.0, z=0.0): return [place(o, at_(O2, r, a, z), (0, 0, a-90)) for o in L]          # what faces +Y looks to angle a, r away from the middle
def rows_of(o): return tri(o)
# ================================================================ copper roofs, chimneys, the round door
def sheets(mb, A, B, C, D, rows, cols, Q, lift=.026, pal=CUS):
    """Big lapped copper sheets on the slope A B (eave, counter-clockwise from outside) C D (top): 4 triangles a sheet, some of them darkened by smoke."""
    n = (B-A).cross(D-A); n = n.normalized() if n.length > 1e-6 else UP; f = lambda u, t: A.lerp(B, u).lerp(D.lerp(C, u), t); mb.face((A, B, C, D) if (C-D).length > .01 else (A, B, C), "2c1a18", n); L0, L1 = (B-A).length, (C-D).length
    for i in range(rows):
        l = L0+(L1-L0)*(i+.4)/rows; m = max(1, round(cols*l/L0)); g = .010/max(.1, l)
        for j in range(m):
            t0, t1 = i/rows, min(1, (i+1.08)/rows); c = tone(Q.choice(pal), .10, .5, Q); c = mix(c, "4a2a24", .35) if Q.random() < .14 else c; p = [f(j/m+g, t0)+n*lift, f((j+1)/m-g, t0)+n*lift, f((j+1)/m-g, t1)+n*.005, f(j/m+g, t1)+n*.005]
            mb.face(p if (p[2]-p[3]).length > .01 else p[:3], [mul(c, 1.16)]*2+[mul(c, .84)]*(2 if (p[2]-p[3]).length > .01 else 1), n); mb.face((p[0]-n*(lift+.012), p[1]-n*(lift+.012), p[1], p[0]), mul(c, 1.55), n+(A-D).normalized())
def hipped(P0, z0, P1, z1, rows, cols, seed=1, rib=.032, eave=.05, trim=brass, bone=iron):
    """A copper roof between two outlines [(x, y)] counter-clockwise with as many corners: sheets, iron ribs on the hips, a thick eave."""
    Q = random.Random(seed); mb = MB(); n = len(P0); b = []; E = MB()
    for i in range(n):
        j = (i+1) % n; A, B, C, D = V((*P0[i], z0)), V((*P0[j], z0)), V((*P1[j], z1)), V((*P1[i], z1)); sheets(mb, A, B, C, D, rows, cols, Q); o = V((B.y-A.y, A.x-B.x, 0)).normalized()
        E.face((A-UP*eave+o*.03, B-UP*eave+o*.03, B+o*.035+UP*.02, A+o*.035+UP*.02), trim(V(), o+UP*.2), o); E.face((A-UP*eave+o*.03, B-UP*eave+o*.03, B-UP*eave-o*.10, A-UP*eave-o*.10), "241715", -UP)
        if rib: b.append(repaint(tube([A+(A-D).normalized()*.05+UP*.02, D+UP*.02], [rib*1.2, rib*.9], IRON, 5), bone))
    return b+[spare(mb.obj()), E.obj()]
def gabled(w, l, z, h, rows, cols, seed=1, over=.10, pal=CUS):
    """A low copper gable, ridge along X, over walls w (along Y) by l (along X): iron ridge beam that ends in brass heads, broad iron boards on both ends."""
    Q = random.Random(seed); mb = MB(); b = []; e = w/2+over; x = l/2+over; z0 = z-over*h/(w/2); T_ = z+h
    for s in (1, -1): sheets(mb, V((-s*x, -s*e, z0)), V((s*x, -s*e, z0)), V((s*x, 0, T_)), V((-s*x, 0, T_)), rows, cols, Q, pal=pal)
    b += [spare(mb.obj())]; wl = MB()
    for s in (1, -1):
        wl.face((V((s*l/2, -w/2, z-.02)), V((s*l/2, w/2, z-.02)), V((s*l/2, 0, T_-.03))), mul(STONE, .82), (s, 0, 0))
        for q in (1, -1):
            p, r = V((s*(x+.005), q*(e+.03), z0-.03)), V((s*(x+.005), 0, T_+.03)); b.append(along(cbox((.07, .10, (r-p).length+.03), color=iron, ch=.014), p, r-p))
    return b+[wl.obj(), repaint(tube([(-x-.10, 0, T_+.035), (x+.10, 0, T_+.035)], [.055, .055], IRON, 6), iron)]+[repaint(ball(.085, (s*(x+.13), 0, T_+.04), BM, detail=1), brass) for s in (1, -1)]
def chimney(x, y, w, z0, z1, n, seed=1, crown=False):
    """A thick square chimney of great blocks; one looks down into its glowing throat. Its fire goes to FIRES."""
    b = []; z = z0; h = (z1-z0)/n
    for i in range(n): k = w*(1-.07*i); b.append(dblock(k, k, h-.010, (x, y, z), (STONE, GRAN, STONE, GRANL)[i % 4], ch=.034, seed=seed+i)); z += h
    k = w*(1-.07*(n-1)); b += [place(o, (x, y, 0)) for o in (round_band([(k*.74, z1-.16), (k*.80, z1-.13), (k*.80, z1-.03), (k*.74, z1)], 4, .5),)]; r = k*.40
    for i in range(4): b.append(place(dblock(k*.98 if i % 2 else k*.50, k*.26, .17, (0, r, z1-.01), BAS, ch=.024, seed=seed+i+9), (x, y, 0), (0, 0, 90*i)))
    g = MB(); g.face([V((x+u*k*.32, y+v*k*.32, z1+.055)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "gold", UP); b.append(g.obj("glow_fire")); R = random.Random(seed)
    b += [ball(k*.13, (x+R.uniform(-.18, .18)*k, y+R.uniform(-.18, .18)*k, z1+.07), "3a2824", (1, 1, .7), 1, .4, seed+i) for i in range(3)]
    if crown: b += [place(o, (x, y, 0), (0, 0, 90*i+45)) for i in range(4) for o in [place(repaint(tube([(0, k*.60, z1-.10), (0, k*.70, z1+.12), (0, k*.56, z1+.40)], [.05, .042, 0], BM, 5), brass))]]
    return b, [EP.flame((x, y, z1+.05), (0, 0, 1), k*.27, k*1.05, .22, "glow_fire", 6, seed), EP.flame((x+k*.10, y-k*.10, z1+.05), (0, 0, 1), k*.15, k*.62, .28, "glow_eye", 5, seed+2)]
def round_door(r=.46, seed=1, n=11, t=.17, ajar=.2, sign=True):
    """The great round door: wedge stones in a ring, a disc of oak bound in iron with the hammer on it, rolled a little aside so the forge light stands in the gap. Faces +Y, its middle at the origin; y=0 lies DOOR before the face of the wall."""
    R = random.Random(seed); mb = MB(); b = []; q = lambda a, k, y: V((math.cos(a)*k, y, math.sin(a)*k)); F, D = .10, -.055
    for i in range(n):
        a0, a1 = [math.pi/2+2*math.pi*(i+j)/n+(.016 if j == 0 else -.016)+math.pi/n for j in (0, 1)]; c = dwarf_stone(GRANL if i % 2 else STONE, R); m = q((a0+a1)/2, 1, 0); o = r+t*(1.18 if i == n-1 else 1); e = .022; hi = mix(mul(c, 1.25), "d8ccc0", .25)
        mb.face((q(a0, r+e, F), q(a1, r+e, F), q(a1, o-e, F), q(a0, o-e, F)), c, (0, 1, 0)); mb.face((q(a0, r+e, F), q(a1, r+e, F), q(a1, r, F-e), q(a0, r, F-e)), hi, -m+V((0, 1, 0))); mb.face((q(a0, r, F-e), q(a1, r, F-e), q(a1, r, D), q(a0, r, D)), ["8a4a34"]*2+["e07a3a"]*2, -m)
        mb.face((q(a0, o-e, F), q(a1, o-e, F), q(a1, o, F-e), q(a0, o, F-e)), hi, m+V((0, 1, 0))); mb.face((q(a0, o, F-e), q(a1, o, F-e), q(a1, o, -.10), q(a0, o, -.10)), mul(c, .8), m)
    g = MB(); g.face([q(2*math.pi*i/18, r, D) for i in range(18)], "gold", (0, 1, 0)); b += [spare(mb.obj()), g.obj("glow_fire")]; d = MB(); x0 = ajar*r*2; k = r*.985; H_ = lambda x: math.sqrt(max(0, k*k-x*x)); under = lambda v: v if math.hypot(v.x, v.z) < r+.05 else V((v.x*(r+.05)/math.hypot(v.x, v.z), v.y, v.z*(r+.05)/math.hypot(v.x, v.z))); X = [-k, -k*.62, -k*.22, k*.22, k*.62, k]; cl = lambda x: x+x0
    for i, (a, c_) in enumerate(zip(X, X[1:])):          # five planks; what lies behind the ring of stones is left away
        m = [a+(c_-a)*j/3 for j in range(4)]; c = tone("6d4326", .12, .6, R); d.face([under(V((cl(x), -.005, -H_(x)))) for x in m]+[under(V((cl(x), -.005, H_(x)))) for x in m[::-1]], [mul(c, .8)]*4+[mul(c, 1.15)]*4, (0, 1, 0))
    for i in range(20):
        a0, a1 = 2*math.pi*i/20, 2*math.pi*(i+1)/20; s = V((x0, 0, 0)); Q4 = [under(x+s) for x in (q(a0, k*.86, .018), q(a1, k*.86, .018), q(a1, k, .018), q(a0, k, .018), q(a1, k, D), q(a0, k, D))]; d.face(Q4[:4], mul(IRONL, 1.0 if i % 2 else .85), (0, 1, 0)); d.face((Q4[3], Q4[2], Q4[4], Q4[5]), IRON, q(a0, 1, 0))
    b.append(spare(d.obj())); x1 = r*.90; b += [place(cbox((x1-x0+k*.80, .03, .07), color=iron, ch=.008), ((x1+x0-k*.80)/2, .004, z-.035)) for z in (-k*.48, k*.48)]
    return b+[spare(place(o, (x0, .035, 0))) for o in (hammer_sign(r*1.9, .04) if sign else [])]          # the door of the house has none: its porch would hide it
def win(w=.13, h=.28, glow="fire"):
    """A narrow window of forge light in a thick frame of basalt, an iron cross before it. Faces +Y, sill at z=0; 40 triangles."""
    t = .042; q = lambda g: [(-w/2-g, -g), (w/2+g, -g), (w/2+g, h-w*.3+g*.6), (0, h+g*1.2), (-w/2-g, h-w*.3+g*.6)]; P, O = q(0), q(t); mb, g = MB(), MB(); at = lambda p, y: V((p[0], y, p[1])); m = V((0, 0, h/2)); g.face([at(x, .016) for x in P], "gold", (0, 1, 0))
    for i in range(5):
        j = (i+1) % 5; o = (at(O[i], 0)+at(O[j], 0))/2-m; mb.face((at(P[i], .052), at(P[j], .052), at(O[j], .046), at(O[i], .046)), mul(BAS, 1.75 if o.z > .02 else 1.35), (0, 1, 0)); mb.face((at(P[i], .052), at(P[j], .052), at(P[j], .014), at(P[i], .014)), "a5492a", -o); mb.face((at(O[i], .046), at(O[j], .046), at(O[j], -.04), at(O[i], -.04)), mul(BAS, 1.5 if o.z > .02 else .8), o)
    for a, b in (((-.010, 0), (.010, h*.97)), ((-w/2, h*.44), (w/2, h*.44+.020))): mb.face([V((x, .024, z)) for x, z in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))], IRON, (0, 1, 0))
    return join([mb.obj(), g.obj("glow_"+glow)], "win")
DOOR = .10          # how far a round door stands before the line its wall is built on
def anvil(k=1.0, hot=True):
    """An anvil on an oak block, a bar on it fresh from the fire."""
    b = [lathe([(.17*k, 0), (.155*k, .20*k)], color=lambda p, n: mul("7c4f2b", 1.25 if n.z > .5 else .8), sides=8, bevel=.012*k), round_band([(.166*k, .05*k), (.178*k, .055*k), (.176*k, .095*k), (.160*k, .10*k)], 8, 0), plate([(-.13*k, 0), (.13*k, 0), (.07*k, .06*k), (.07*k, .11*k), (.15*k, .16*k), (.15*k, .22*k), (-.15*k, .22*k), (-.27*k, .20*k), (-.10*k, .13*k), (-.07*k, .06*k)], .14*k, IRONL, .010)]
    place(b[-1], (0, 0, .20*k)); return b+([cbox((.20*k, .045*k, .035*k), (.0, 0, .42*k), "gold", ch=.006, kind="glow_fire")] if hot else [])
def ingots(at, n=6, seed=1, c=BM):
    b = []; R = random.Random(seed)
    for i, (x, y, z) in enumerate(((-.09, 0, 0), (0, 0, 0), (.09, 0, 0), (-.045, 0, .055), (.045, 0, .055), (0, 0, .11))[:n]): b.append(repaint(cbox((.075, .19, .05), (at[0]+x, at[1]+y, at[2]+z), taper=.8, ch=.008), lambda p, q, k=R.uniform(.85, 1.15): mul(BT if q.z > .4 else BM, k)))
    return b
def keg(at, r=.12, h=.26, seed=1): return [place(lathe([(r*.84, 0), (r, h*.3), (r, h*.7), (r*.84, h)], color=lambda p, n: mul("80512c", 1.2 if n.z > .5 else .8 if int(math.degrees(math.atan2(n.y, n.x))/36) % 2 else 1), sides=9, bevel=0), at), *[place(round_band([(r*.99, h*z), (r*1.05, h*z+.008), (r*1.05, h*z+.035), (r*.99, h*z+.045)], 9, 0), at) for z in (.16, .68)]]
def tongue(at, k=1.0, seed=1): return [EP.flame(at, (0, 0, 1), .085*k, .34*k, .25, "glow_fire", 6, seed), EP.flame(V(at)+V((.02*k, -.03*k, 0)), (0, 0, 1), .05*k, .2*k, .3, "glow_eye", 5, seed+3)]
def firebowl(c, k, seed): return fire_bowl(V(c), k, seed)
# ================================================================ what stands at every rank
def ground(R):
    b = [lathe([(2.0, -.02), (1.98, .03)], color="4a4240", sides=6, bevel=0), hex_paving(.62, 1.60, .032, 3, 2, R, "7a6e68")]; mb = MB()
    for i in range(6):          # the six corners are living rock and go on down: the land beside them may lie lower
        c = hx(RW, 60*i)
        for k in range(8):
            a = 60*i+45*k+R.uniform(-9, 9); inn = abs((45*k+180) % 360-180) > 100; r = .33+R.uniform(-.02, .04); p = c+hx(r, a); t = R.uniform(.30, .52) if inn else R.uniform(.10, .46); column(mb, p.x, p.y, R.uniform(.135, .175), t+(.05 if inn else 1.45), R, -.05 if inn else -1.45)
        column(mb, c.x, c.y, .24, .74+R.uniform(0, .16), R, -.05)
    b.append(mb.obj()); J = [-.52, -.18, .16, .50]
    b.append(paving([(V((x1, y1, .03)), V((x0, y1, .03)), V((x0, y0, .03)), V((x1, y0, .03))) for y0, y1, k in ((1.98, 2.26, 1), (2.28, 2.56, .82)) for x0, x1 in zip([j*k for j in J], [j*k for j in J[1:]])], .03, "84776f", R))
    for i in range(6):
        for e in (-.62, .10, .55): n = hx(1, 60*i+30); u = hx(1, 60*i+120); p = n*(RW*AP+R.uniform(.24, .34))+u*(e+R.uniform(-.1, .1)); b.append(tuft((p.x, p.y, 0), R.uniform(.10, .15), 5, .035, seed=R.random())) if i != 1 or abs(e) > .5 else None
    return b
def raw_wall(R):
    """Rank 1: a ring of raw basalt pillars as the mountain gave them, uneven, bound with iron where they were set by hand; two rough posts and a beam for a gate."""
    mb = MB(); b = []
    for i in range(6):
        n, u = hx(1, 60*i+30), hx(1, 60*i+120); d = RW*AP
        for k in range(8):
            x = -.70+.20*k
            if i == 1 and abs(x) < .56: continue
            p = n*(d+R.uniform(-.03, .03))+u*(x+R.uniform(-.02, .02)); column(mb, p.x, p.y, R.uniform(.115, .14), .50+.16*math.sin(k*1.9+i*2)+R.uniform(-.05, .09), R, -.12, (-n.x*.06, -n.y*.06), "57515c")
            if k % 2 and i != 1: p = n*(d-.17)+u*x; column(mb, p.x, p.y, .10, R.uniform(.30, .42), R, -.02)
        if i != 1: b += turn([cbox((1.40, .035, .075), (0, .135, .26), iron, ch=.010)]+[place(ball(.026, color=BT, detail=1), (x, .16, .30)) for x in (-.6, -.2, .2, .6)], 60*i+30, d)
    b.append(mb.obj()); y = RW*AP
    for s in (-1, 1): b += [dblock(.30, .34, .56, (s*.50, y, 0), STONE, ch=.04, seed=3+s), dblock(.26, .30, .42, (s*.50, y, .55), GRANL, ch=.04, seed=5+s)]+[place(o, (s*.50, y, .97)) for o in keg_bowl(.13)]+tongue((s*.50, y, 1.08), .95, 4+s)
    b += [cbox((1.42, .16, .15), (0, y, .80), lambda p, n: mul("7c4f2b", 1.25 if n.z > .5 else .85), ch=.02)]+[place(o, (0, y+.10, .82)) for o in hammer_sign(1.35, .05)]; return b
def keg_bowl(r): return [repaint(lathe([(r*.5, 0), (r*.95, .07), (r*1.05, .11), (r*.85, .115), (r*.6, .08)], color=IRON, sides=8, bevel=0), iron)]
def smithy(R):
    """Rank 1: one squat house of great blocks under a low copper roof, a chimney far too big for it, a round door."""
    c = (0, -.22); b = [ring_wall(DW.octo(1.72, 1.16, .16, c), DW.octo(1.66, 1.10, .16, c), .03, .74, 2, .36, 3, lo=True, **W_), DW.slab(DW.octo(1.78, 1.22, .16, c), .73, .07, BAS)]
    b += [place(o, (0, c[1], 0)) for o in gabled(1.16, 1.60, .82, .46, 3, 5, 4)]
    b += [place(o, (.28, c[1]+.58+DOOR, .42)) for o in round_door(.27, 3, 9, .11)]
    for x in (-.42,): b.append(place(win(.13, .26), (x, c[1]+.625, .32)))
    for x in (-.05, .45): b.append(place(win(.14, .26), (x, c[1]-.625, .32), (0, 0, 180)))
    b.append(place(win(.14, .26), (.89, c[1], .32), (0, 0, -90))); q, f = chimney(-.62, -.62, .62, .0, 2.02, 4, 5); FIRES.append(("R1_1", "Smoke1", f, V((-.62, -.62, 2.05)))); b += q
    b += [place(o, (-.62, -.94, 1.62), (0, 0, 180)) for o in red_cloth(.36, .72, 3)]+[place(o, (-.93, -.62, 1.62), (0, 0, 90)) for o in red_cloth(.30, .58, 5)]
    return b
def forge_yard(R):
    """Rank 1: what a smith needs, out in the open beside his house: a hearth of blocks with a blade in its coals, a trough to quench it, a cart of ore."""
    b = [dblock(.46, .74, .30, (0, 0, .02), STONE, ch=.036, seed=11), dblock(.50, .16, .46, (0, .36, .02), BAS, ch=.034, seed=12)]+[dblock(.10, .56, .10, (s*.20, -.06, .31), GRAN, ch=.02, seed=14+s) for s in (-1, 1)]+[dblock(.32, .10, .10, (0, -.32, .31), GRANL, ch=.02, seed=17)]
    g = MB(); g.face([V((x, y, .375)) for x, y in ((-.16, -.28), (.16, -.28), (.16, .29), (-.16, .29))], "gold", UP); b.append(g.obj("glow_fire")); Q = random.Random(3)
    b += [ball(.055, (Q.uniform(-.12, .12), -.24+.075*i, .385), "3a2824", (1, 1, .7), 1, .4, i) for i in range(7)]+[repaint(cbox((.05, .44, .022), (.02, -.24, .43), ch=.006), lambda p, n: mul("d8d4cc", 1.15 if n.z > .5 else .8)), repaint(cbox((.15, .04, .035), (.02, -.47, .425), ch=.006), brass)]+tongue((-.03, .10, .38), 1.15, 6)
    b = [place(o, (1.13, -.34, .02), (0, 0, 4)) for o in b]
    t = [cbox((.26, .50, .17), (0, 0, .02), lambda p, n: mul("6b4327", 1.2 if n.z > .5 else .8), ch=.014), cbox((.19, .43, .012), (0, 0, .185), "4f8fa6", ch=.002)]+[repaint(cbox((.275, .035, .175), (0, y, .02), ch=.004), iron) for y in (-.15, .15)]; b += [place(o, (1.02, .32, .02), (0, 0, -24)) for o in t]
    c = [cbox((.34, .46, .22), (0, 0, .13), lambda p, n: mul("7c4f2b", 1.2 if n.z > .5 else .8), taper=1.18, ch=.014), repaint(cbox((.42, .035, .05), (0, .235, .30), ch=.006), iron), repaint(cbox((.42, .035, .05), (0, -.235, .30), ch=.006), iron)]+[ball(.095, (Q.uniform(-.09, .09), -.15+.10*i, .36+.03*(i % 2)), ("c0693a", "57515c", "d08a45", "6a6270")[i], (1, 1, .8), 1, .45, i+4) for i in range(4)]
    c += [place(repaint(lathe([(.10, -.025), (.10, .025)], color=IRON, sides=9, bevel=.008), iron), (s*.215, y, .11), (0, 90, 0)) for s in (-1, 1) for y in (-.13, .13)]
    return b+[place(o, (-1.12, .10, .03), (0, 0, 14)) for o in c]
def yard(R):
    b = [place(o, (.90, .92, .03), (0, 0, 25)) for o in anvil(1.25)]+ingots((-.95, .72, .04), 6, 2)+keg((-.62, 1.06, .03), .13, .28)+keg((-.90, 1.02, .03), .11, .24)+keg((1.22, .52, .03), .13, .28)
    return b
# ================================================================ rank 2: squared walls, squat towers, the round gate, a real hall
def curtain(i, R):
    n = hx(1, 60*i+30); d = RW*AP; b = []; far = False
    o = [flat_wall((.74, 0), (-.74, 0), -.10, .84, 3, 4, 10+i, lean=.03, lo=True, **W_), flat_wall((-.74, -.34), (.74, -.34), .03, .84, 2, 3, 30+i, lo=True, **W_), DW.slab([(-.76, -.40), (.76, -.40), (.76, .07), (-.76, .07)], .83, .09, BAS)]
    o += [dblock(.25, .17, .20, (x, -.02, .915), (STONE, GRAN)[k % 2], ch=.030, seed=i*5+k) for k, x in enumerate((-.60, -.20, .20, .60))]
    o += [place(win(.13, .28), (x, .04, .34)) for x in (-.46, .46)]+[place(x, (0, .055, .86)) for x in red_cloth(.42, .60, i+2)]
    return turn(o, 60*i+30, d)
def tower(i, R):
    """A squat eight-sided tower on the living rock; its stone goes down on the outer side."""
    c = hx(RW, 60*i); b = [poly_wall(.555, .50, -.02, 1.16, 3, 1, 8, .5, 50+i, lo=True, **W_), DW.slab([hx(.585, 45*k+22.5)[:2] for k in range(8)], 1.15, .10, BAS)]
    b.append(round_band([(.555, .86), (.60, .88), (.60, .95), (.555, .97)], 8, .5, brass))
    for a in (-48, 0, 48) if i not in (1, 2) else (-48, 0): a = 60*i+a; a = round((a)/45)*45; b += [place(win(.12, .30), at_(O2, .537, a, .42), (0, 0, a-90))]
    return [place(o, (c.x, c.y, 0)) for o in b]
def tower_fire(i):
    c = hx(RW, 60*i); b = [place(dblock(.20, .15, .18, (0, .45, 1.235), (STONE, GRAN)[k % 2], ch=.028, seed=k+i), rot=(0, 0, 45*k)) for k in range(8) if k % 2 == 0]+fire_bowl(V((0, 0, 1.22)), 1.22, i+3); return [place(o, (c.x, c.y, 0)) for o in b]
def gatehouse(R):
    y = RW*AP; b = [ring_wall(DW.octo(1.62, .70, .12, (0, y-.02)), DW.octo(1.56, .64, .12, (0, y-.02)), .0, 1.30, 3, .40, 3, lo=True, **W_), DW.slab(DW.octo(1.68, .78, .12, (0, y-.02)), 1.29, .10, BAS)]
    b += [place(o, (0, y+.33+DOOR, .53)) for o in round_door(.43, 2, 13, .14)]+[place(o, (0, y-.37-DOOR, .48), (0, 0, 180)) for o in round_door(.35, 5, 9, .12)]
    b += [ring_wall(DW.octo(.92, .56, .10, (0, y-.02)), DW.octo(.84, .50, .10, (0, y-.02)), 1.38, 1.74, 1, .34, 5, lo=True, **W_)]+[place(o, (0, y-.02, 0)) for o in gabled(.58, .84, 1.76, .30, 2, 3, 6, .08)]
    return b+[place(o, (0, y+.31, 1.57)) for o in hammer_sign(1.25, .06)]
def gate_teeth():
    y = RW*AP; b = []
    for s in (-1, 1): b += [dblock(.24, .20, .20, (s*.66, y+.22, 1.385), STONE, ch=.03, seed=s+4), dblock(.24, .20, .20, (s*.66, y-.24, 1.385), GRAN, ch=.03, seed=s+6)]
    return b
def hall(R):
    """Rank 2: the smithy has become a hall: longer, higher, a second roof on the first and a chimney at each end."""
    c = (0, -.16); b = [ring_wall(DW.octo(1.96, 1.62, .30, c), DW.octo(1.88, 1.54, .30, c), .03, 1.02, 3, .40, 3, lo=True, **W_), DW.slab(DW.octo(2.04, 1.70, .30, c), 1.01, .09, BAS)]
    P0, P1 = DW.octo(2.12, 1.78, .32, c), DW.octo(1.26, .92, .18, c); b += hipped(P0, 1.14, P1, 1.50, 2, 4, 5); b += [ring_wall(DW.octo(1.16, .82, .16, c), DW.octo(1.12, .78, .16, c), 1.46, 1.80, 1, .34, 6, lo=True, **W_)]
    b += [place(o, (0, c[1], 0)) for o in gabled(.84, 1.14, 1.84, .42, 2, 4, 7)]
    for x in (-.30, .0, .30): b += [place(win(.14, .20, "window"), (x, c[1]+.435, 1.52)), place(win(.14, .20, "window"), (x, c[1]-.435, 1.52), (0, 0, 180))]
    b += [place(o, (0, c[1]+.80+DOOR, .50)) for o in round_door(.33, 3, 9, .12)]
    for x in (-.45, .45): b += [place(win(.15, .36), (x, c[1]-.84, .40), (0, 0, 180)), place(win(.13, .30), (x*1.35, c[1]+.84, .40))]
    b += [place(o, (0, c[1]-.83, .98), (0, 0, 180)) for o in red_cloth(.40, .74, 3)]
    for s, (z, k) in ((-1, (2.50, .56)), (1, (2.22, .48))): q, f = chimney(s*.93, c[1]-.12, k, .0, z, 5, 8+s); b += q; FIRES.append(("R2_2", "Smoke2%s" % "ab"[s > 0], f, V((s*.93, c[1]-.12, z+.03))))
    return b
# ================================================================ rank 3: the hold rises in steps, crags lean on it, copper caps on the towers, stone smiths keep watch on the walls
OCT = lambda r, n=8, s=.5: [hx(r, 360*(k+s)/n)[:2] for k in range(n)]
def hold(R):
    b = [poly_wall(1.40, 1.33, .02, 1.36, 3, 2, 8, .5, 21, lo=True, **W_), DW.slab(OCT(1.42), 1.35, .10, BAS)]+hipped(OCT(1.46), 1.50, OCT(1.02), 1.92, 2, 3, 9)
    b += [poly_wall(1.00, .95, 1.80, 2.62, 2, 2, 8, .5, 22, lo=True, **W_), DW.slab(OCT(1.06), 2.61, .11, BAS), round_band([(1.01, 2.40), (1.06, 2.42), (1.06, 2.52), (1.01, 2.55)], 8, .5, brass)]
    for k in range(8):
        a = 45*k; b.append(place(win(.22, .42, "fire" if k % 2 else "window"), at_(O2, .945, a, 1.96), (0, 0, a-90)))
        if a != 90: b.append(place(win(.17, .44), at_(O2, 1.31, a, .56), (0, 0, a-90)))
    b += [place(o, (0, 1.28+DOOR, .56)) for o in round_door(.38, 3, 9, .13)]; mb = MB()
    for a0 in (0, 180, 225, 315):          # the mountain itself comes up through the walls
        for k, (da, r, rr, h) in enumerate(((-8, 1.44, .15, .74), (0, 1.38, .20, 1.24), (8, 1.45, .14, .56), (-4, 1.20, .19, 1.86), (6, 1.17, .16, 1.58), (0, 1.02, .17, 2.34))):
            p = at_(O2, r, a0+da); column(mb, p.x, p.y, rr, h+R.uniform(-.08, .10), R, .0, (-p.x*.05, -p.y*.05))
    b.append(mb.obj())
    for n, a in enumerate((2, 178, 228, 312)): p = at_(O2, 1.12, a); z = (2.40, 2.56, 3.30, 3.10)[n]; q, f = chimney(p.x, p.y, .46, 1.20, z, 4, 30+n, True); b += q; FIRES.append(("R3_4", "Smoke3%s" % "abcd"[n], f, V((p.x, p.y, z+.03))))
    return b
def crown_roof(R):
    """Rank 3 only: a broad copper helm on the hold, brass ring and the hammer on top."""
    b = hipped(OCT(1.14), 2.78, OCT(.62), 3.16, 2, 3, 12)+hipped(OCT(.62), 3.17, OCT(.16), 3.86, 2, 2, 13, .03, .02); b += [round_band([(.62, 3.12), (.70, 3.15), (.70, 3.23), (.62, 3.27)], 8, .5, brass), round_band([(.17, 3.80), (.24, 3.84), (.24, 3.92), (.10, 4.0), (.02, 4.02)], 8, .5, brass)]
    return b+[place(o, (0, 0, 4.30)) for o in warhammer(1.25)]+[o for a in (45, 135, 270) for o in turn(red_cloth(.46, .74, a), a, 1.29, 1.35)]
def warhammer(k=1.0, glow=True):
    """The great hammer of the house, haft down, its head as heavy as a man: the same from both sides, so it may turn for ever by halves."""
    b = [repaint(cbox((.10*k, .10*k, .62*k), (0, 0, -.30*k), ch=.014), iron), repaint(cbox((.13*k, .13*k, .07*k), (0, 0, -.32*k), ch=.014), brass), repaint(cbox((.44*k, .27*k, .27*k), (0, 0, .28*k), ch=.030), iron)]
    for s in (-1, 1): b += [repaint(cbox((.13*k, .35*k, .35*k), (s*.27*k, 0, .24*k), ch=.030), brass), repaint(cbox((.05*k, .27*k, .27*k), (s*.35*k, 0, .28*k), ch=.012), brass)]
    if glow: b += [place(rune(1, .17*k, .030*k, "glow_fire"), (0, .137*k, .415*k), (0, 0, 0)), place(place(rune(1, .17*k, .030*k, "glow_fire"), (0, .137*k, .415*k)), rot=(0, 0, 180))]
    return b+[repaint(lathe([(.09*k, .55*k), (.05*k, .60*k), (0, .72*k)], color=BM, sides=4, bevel=0, spin=.5), brass)]
def tower_cap(i):
    c = hx(RW, 60*i); b = [poly_wall(.44, .42, 1.22, 1.62, 1, 1, 8, .5, 70+i, lo=True, **W_)]+[place(win(.15, .24, "window"), at_(O2, .440, 45*k, 1.29), (0, 0, 45*k-90)) for k in range(8) if k % 2 == i % 2]
    b += hipped(OCT(.62), 1.70, OCT(.34), 1.96, 1, 1, 20+i, .026)+hipped(OCT(.34), 1.97, OCT(.07), 2.42, 1, 1, 30+i, .024, .02)+[repaint(lathe([(.10, 2.38), (.13, 2.43), (.07, 2.50), (0, 2.70)], color=BM, sides=6, bevel=0), brass)]; return [place(o, (c.x, c.y, 0)) for o in b]
def tower_helm(i):
    """Rank 4: every tower a storey higher, two rows of lit windows, a steep copper helm with ribs and horns of brass."""
    c = hx(RW, 60*i); b = [poly_wall(.46, .43, 1.22, 2.02, 2, 1, 8, .5, 90+i, lo=True, **W_), round_band([(.45, 1.60), (.51, 1.62), (.51, 1.69), (.45, 1.71)], 8, .5, brass)]+[place(win(.15, .24, "window" if (k+i) % 2 else "fire"), at_(O2, .455-.012*u, 45*k, 1.28+.43*u), (0, 0, 45*k-90)) for k in range(8) for u in (0, 1) if u or k % 2 == i % 2]
    b += hipped(OCT(.66), 2.08, OCT(.36), 2.42, 1, 1, 20+i, .030, bone=brass)+hipped(OCT(.36), 2.43, OCT(.07), 3.02, 1, 1, 30+i, .028, .02, bone=brass)+[round_band([(.35, 2.38), (.42, 2.41), (.42, 2.48), (.35, 2.51)], 8, .5, brass), repaint(lathe([(.10, 2.98), (.15, 3.05), (.08, 3.13), (0, 3.42)], color=BM, sides=6, bevel=0), brass)]
    b += [repaint(tube([at_(O2, .62, 90*k+22.5, 2.06), at_(O2, .80, 90*k+22.5, 2.12), at_(O2, .84, 90*k+22.5, 2.38)], [.055, .042, 0], BM, 5), brass) for k in range(4)]; return [place(o, (c.x, c.y, 0)) for o in b]
def stone_smith(seed=1):
    """A guard hewn from granite: helm, a beard to his belt, both fists on the hammer before him. Feet at z=0, faces +Y, 1.15 high."""
    s = GRANL; f = lambda c, k=1.0: (lambda p, n: mul(c, (1.22 if n.z > .5 else .95 if n.z > -.3 else .6)*k)); b = [dblock(.46, .42, .22, (0, 0, 0), BAS, ch=.03, seed=seed)]
    b += [place(lathe([(.20, .22), (.225, .42), (.235, .62), (.17, .78)], color=f(s, .9), sides=8, bevel=0, spin=.5), scale=(1, .82, 1)), ball(.13, (0, .02, .86), f(s), (1, 1, 1), 1), repaint(lathe([(.150, .88), (.160, .92), (.130, 1.03), (.05, 1.10)], color=BM, sides=8, bevel=0), lambda p, n: mul("6a6672", 1.4 if n.z > .4 else .9)), repaint(lathe([(.165, .87), (.180, .885), (.180, .925), (.160, .94)], color=BM, sides=8, bevel=0), brass), repaint(cbox((.05, .30, .06), (0, 0, 1.06), ch=.012), brass)]
    b += [cprism([(-.13, .86), (.13, .86), (.15, .70), (.07, .46), (0, .38), (-.07, .46), (-.15, .70)], .10, (0, .17, 0), f("b9552a", 1.0), ch=.018)]
    for q in (-1, 1): b += [ball(.105, (q*.235, .0, .72), f(STONE), (1, 1, .9), 1), tube([(q*.25, .0, .70), (q*.27, .12, .54), (q*.05, .27, .52)], [.075, .070, .055], f(s, .95), 6)]
    return b+[repaint(tube([(0, .28, .60), (0, .28, .34)], [.030, .030], IRON, 6), iron), repaint(cbox((.36, .16, .17), (0, .28, .20), ch=.022), brass)]
# ================================================================ rank 4: the forge heart, lava, the dragon over the gate
HEART = V((0, -.20, 3.42))
def fall(a, w, pts, seed):
    """A stream of lava in a stone gutter down the steps of the hold: pts = [(r, z)] from the top. It winds a little, a bright thread in the red, crust drifting on it."""
    d, s = hx(1, a), hx(1, a+90); hot, red, st = MB(), MB(), MB(); L = [d*r+UP*z for r, z in pts]; R = random.Random(seed); x0, k0 = 0, .24
    for p, q in zip(L, L[1:]):
        n = s.cross(q-p); n = n if n.dot(d+UP*.6) > 0 else -n; n.normalize(); m = max(1, round((q-p).length/.17)); red.face((p-s*w/2, p+s*w/2, q+s*w/2, q-s*w/2), "gold", n)
        for i in range(m):
            u, v = p.lerp(q, i/m)+n*.012, p.lerp(q, (i+1)/m)+n*.012; x1, k1 = R.uniform(-.13, .13)*w, R.uniform(.13, .34); hot.face((u+s*(x0-k0*w), u+s*(x0+k0*w), v+s*(x1+k1*w), v+s*(x1-k1*w)), "gold", n); x0, k0 = x1, k1
            if R.random() < .45: c = u.lerp(v, .5)+n*.022+s*R.choice((-1, 1))*w*R.uniform(.24, .36); e = (q-p).normalized()*R.uniform(.05, .08); f = s*w*R.uniform(.09, .15); st.face((c-e, c+f, c+e*1.2, c-f), "3a2022", n)
        for e in (-1, 1): o = s*e; m = p+o*w/2, q+o*w/2; k = o*.085; st.face((m[0]+n*.075, m[1]+n*.075, m[1]+k+n*.06, m[0]+k+n*.06), mul(BAS, 1.6), n); st.face((m[0]+n*.075, m[1]+n*.075, m[1], m[0]), "c4502c", -o); st.face((m[0]+k+n*.06, m[1]+k+n*.06, m[1]+k-n*.08, m[0]+k-n*.08), mul(BAS, .9), o)
    return [red.obj("glow_ember"), hot.obj("glow_fire"), spare(st.obj())]
def peak(R):
    """The top of the mountain broken open: basalt climbs round the hold, a broken ring of it stands about a pool of lava, and six iron claws with brass tips hold the forge heart over it."""
    b = []; mb = MB(); c = HEART
    for k in range(20):
        a = 18*k+R.uniform(-4, 4); r = .88+R.uniform(-.04, .04); h = .20+.26*abs(math.sin(math.radians(a*1.5+20)))+R.uniform(-.05, .08)
        if min(abs((a-x+180) % 360-180) for x in (45, 135, 270)) < 14 or abs((a-90+180) % 360-180) < 30: continue
        p = at_(O2, r, a); column(mb, p.x, p.y, .150, h+.1, R, 2.62, (p.x*.14, p.y*.14), heat=.5)
    for a0 in (22, 158, 203, 337, 248, 292):          # the mountain has grown: crags between the chimneys, higher than the roofs
        for da, r, rr, z0, z1 in ((0, 1.10, .19, 1.3, 2.86), (-8, 1.26, .16, .9, 2.30), (8, 1.28, .15, .9, 2.06), (2, 1.42, .14, .0, 1.70), (-9, 1.47, .12, .0, 1.18)): p = at_(O2, r, a0+da+R.uniform(-2, 2)); column(mb, p.x, p.y, rr, z1-z0+R.uniform(-.12, .14), R, z0, (-p.x*.05, -p.y*.05), "57515c")
    b.append(mb.obj()); b += lava(ngon(.82, 14), lambda x, y, h: V((x, y, 2.76+h)), R, 9, .30)
    for k in range(6):
        a = 60*k; q = lambda r, z: at_((c.x, c.y), r, a, z); b += [repaint(tube([q(.74, 2.70), q(.88, 2.98), q(.90, 3.36), q(.78, 3.74)], [.095, .085, .070, .055], IRON, 6), iron), repaint(tube([q(.80, 3.70), q(.74, 3.86), q(.76, 4.10)], [.070, .055, 0], BM, 6), brass), repaint(aim(ball(.095, color=BM, detail=1, squash=(1, 1, .7)), q(.93, 3.10), hx(1, a)), brass)]
    b.append(place(round_band([(.85, 2.90), (.91, 2.92), (.91, 3.00), (.85, 3.02), (.80, 3.00), (.80, 2.92)], 12, 0, iron), (c.x, c.y, 0)))
    for i, a in enumerate((45, 135, 270)): b += fall(a, .34, [(.62, 2.80), (1.03, 2.78), (1.09, 2.62), (1.07, 1.98), (1.42, 1.58), (1.47, 1.42), (1.43, .06)], 3+i)
    return b
def wing(s):
    """One spread wing of the dragon, s = side: arm, four fingers of brass, dark red skin between them with a scalloped edge. It lies over the hold like a second roof."""
    P = lambda x, y, z: V((s*x, y, z)); S, E, W = P(.30, .86, 2.55), P(.92, 1.00, 3.50), P(1.42, .84, 4.12); b = [repaint(tube([S, P(.62, .98, 3.0), E], [.17, .15, .11], IRON, 7), iron), repaint(tube([E, P(1.18, .95, 3.86), W], [.11, .095, .085], IRON, 7), iron), repaint(ball(.135, E, BM, detail=1), brass), repaint(ball(.12, W, BM, detail=1), brass), repaint(tube([W, P(1.44, .96, 4.36), P(1.38, 1.04, 4.62)], [.07, .05, 0], BM, 5), brass)]
    F = [[A, A.lerp(B, .35)+UP*h, A.lerp(B, .70)+UP*h*.9, B] for A, B, h in ((W, P(2.52, .62, 4.14), .16), (W, P(2.62, -.12, 3.78), .20), (W, P(2.24, -.74, 3.50), .22), (W, P(1.62, -1.00, 3.36), .22), (E, P(1.24, -.46, 3.34), .14))]; g, n = MB(), 6
    def at(f, t): x = t*3; i = min(2, int(x)); return f[i].lerp(f[i+1], x-i)
    for f in F: b.append(repaint(tube(f, [.062, .050, .036, .012], BM, 5), brass))
    for j, (f, h) in enumerate(zip(F, F[1:])):
        q = lambda i, v: (lambda t: at(f, t).lerp(at(h, t), v)-UP*.07*math.sin(math.pi*v)*t)(i/n*(1-.17*math.sin(math.pi*v)))
        for i in range(n):
            for v in range(3):
                A, B, C, D = q(i, v/3), q(i, (v+1)/3), q(i+1, (v+1)/3), q(i+1, v/3); c = mul(mix("74141a", "cc3324", (i+.5)/n), (1.06, .90, 1.0)[v]); g.face((A, B, C, D), c, UP+P(0, -.3, 0)*.5); k = UP*.012; g.face((A-k, B-k, C-k, D-k), mul(c, .62), -UP)
    return b+[spare(g.obj())]
def ember_ball(r, gap=.76, open_=.70, seed=8, low=-1):
    """What burns in the hold: a lump of the mountain's own fire in a black crust that has broken into plates. Fire stands in every crack, deep red below, yellow on top where the crust is gone."""
    R = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    for v in bm.verts: v.co = (v.co+V([R.uniform(-.13, .13) for _ in range(3)])).normalized()
    G = {"ember": MB(), "fire": MB(), "eye": MB()}; st = MB()
    for f in bm.faces: P = [v.co*r*.93 for v in f.verts]; z = sum(p.z for p in P)/3/r; G["eye" if z > .62 else "fire" if z > -.15 else "ember"].face(P, "gold", sum(P, V()))
    for v in bm.verts:
        n = v.co.normalized()
        if n.z > open_ or n.z < low: continue
        t = n.cross(V((.31, .22, .92))).normalized(); u = n.cross(t); C = sorted([(lambda c: (math.atan2(c.dot(u), c.dot(t)), c))((sum((w.co for w in f.verts), V())/3).normalized()) for f in v.link_faces], key=lambda q: q[0]); k = gap*R.uniform(.88, 1.06); c = tone("3b2a30", .22, .5, R); c = mix(c, "57515c", .3) if R.random() < .3 else c
        P = [(n+(q-n)*k)*r*.92 for _, q in C]; Q = [(n+(q-n)*k*.80)*r*1.05 for _, q in C]; m = len(P)
        for i in range(m): j = (i+1) % m; st.face((P[i], P[j], Q[j], Q[i]), ["c8481e", "c8481e", mul(c, 1.5), mul(c, 1.5)], P[i]+P[j]-n*r*1.84)
        st.face(Q, mul(c, 1.0+.35*max(0, n.z)), n)
    bm.free(); return [m.obj("glow_"+g) for g, m in G.items() if m.f]+[spare(st.obj())]
def blaze(at, r, h, seed=1, n=5):
    """The fire that stands on such a lump: one great tongue, yellow in red, and small ones licking up round it."""
    at = V(at); b = [EP.flame(at, (0, .08, 1), r*.38, h, .16, "glow_fire", 7, seed), EP.flame(at+V((0, -r*.24, -.02)), (0, 0, 1), r*.27, h*.62, .20, "glow_eye", 6, seed+1)]
    for i in range(n): a = 360/n*i+20; d = hx(1, a); b.append(EP.flame(at+d*r*.52-UP*r*.14, d*.22+UP, r*.22, h*(.44 if i % 2 else .58), .22, "glow_ember", 5, seed+3+i))
    return b
NECK4 = [((0, .62, 2.25), .47), ((0, .98, 2.62), .44), ((0, 1.02, 3.06), .39), ((0, 1.10, 3.46), .36), ((0, 1.42, 3.64), .34)]
def beast(R):
    """The iron dragon grown out of the mountain: neck in lapped plates, fins of brass. Returns the neck and where the skull sits."""
    b, tops = scales([(V(p), r) for p, r in NECK4], 6, up=lambda t: V((0, -1, .3+t*1.2)), seed=5, rim=lambda i: i % 2 == 1, glow=lambda i: i % 2 == 0, N=10)
    for p, d, u, t in tops: b.append(fin(p-u*.02, d, u, .36, .34, .055))
    return b
def splendour(R):
    """Brass and runes over what already stands."""
    b = []
    for i in range(6):
        if i == 1: continue
        o = [repaint(plate([(-.115, 0), (.115, 0), (.09, .10), (0, .26), (-.09, .10)], .13, BM, .016), brass) for _ in range(4)]; o = [place(x, (dx, -.02, 1.11)) for x, dx in zip(o, (-.60, -.20, .20, .60))]
        o += [place(rune(i+k, .20, .030, "glow_fire"), (x, .045, .72)) for k, x in enumerate((-.62, -.34, .34, .62))]; b += turn(o, 60*i+30, RW*AP)
    for i in range(6): c = hx(RW, 60*i); b += [place(o, (c.x, c.y, 0)) for o in [round_band([(.60, 1.12), (.65, 1.15), (.65, 1.24), (.58, 1.28)], 8, .5, brass)]]
    y = RW*AP
    for s in (-1, 1): b += [place(x, (s*.70, y+.36, 1.26)) for x in red_cloth(.26, .74, 3+s)]+[place(o, (s*.56, 2.40, .03)) for o in fire_bowl(V((0, 0, 0)), 1.0, 5+s)]
    return b
# ================================================================ together
def span(o):
    while o.parent: o = o.parent
    return int(o.name[1]), int(o.name[3])
def shade_ranks(cells, ao=.46, reach=.75, rays=24, keep=.72):
    """The baked contact shade, each part only from what stands whenever it stands: nothing keeps the shadow of a thing that comes later or is gone."""
    ms = [o for o in bpy.context.scene.objects if o.type == "MESH"]; R = random.Random(1); dirs = []
    while len(dirs) < rays:
        d = V([R.uniform(-1, 1) for _ in range(3)])
        if .1 < d.length < 1: dirs.append(d.normalized())
    for g in sorted({span(o) for o in ms}):
        Vs, F = [], []
        for o in ms:
            s = span(o)
            if s[0] <= g[0] and s[1] >= g[1]: n = len(Vs); Vs += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[n+i for i in p.vertices] for p in o.data.polygons]
        for c in cells: n = len(Vs); Vs += [V((c[0]+math.cos(math.radians(60*j)), c[1]+math.sin(math.radians(60*j)), -.001)) for j in range(6)]; F.append(list(range(n, n+6)))
        tree = BVHTree.FromPolygons(Vs, F)
        for o in ms:
            if span(o) != g: continue
            me = o.data; me.set_sharp_from_angle(angle=math.radians(38)); la = me.color_attributes["Col"].data; mw = o.matrix_world; sp = [d.value for d in me.attributes["spare"].data] if "spare" in me.attributes else None; cache = {}; dull = [not m.name.startswith("glow_") for m in me.materials]
            for p in me.polygons:
                if not dull[p.material_index]: continue
                pn = p.normal; k0 = (round(pn.x, 1), round(pn.y, 1), round(pn.z, 1)); q_ = 1-keep if sp and sp[p.index] else 1
                for li in p.loop_indices:
                    vi = me.loops[li].vertex_index; k = (vi, k0); a = cache.get(k)
                    if a is None:
                        pos = (mw @ me.vertices[vi].co).lerp(mw @ p.center, .06)+pn*.008; hit = w = 0
                        for d in dirs:
                            q = d.dot(pn); dd = d if q > 0 else -d; q = abs(q); w += q; h = tree.ray_cast(pos, dd, reach)
                            if h[0] is not None: hit += q*(1-h[3]/reach)
                        a = 1-ao*min(1, 1.5*hit/w); cache[k] = a
                    a = 1-(1-a)*q_; c = la[li].color; la[li].color = (c[0]*(a+.05*(1-a)), c[1]*a, c[2]*(a+.10*(1-a)), 1)
            if sp: me.attributes.remove(me.attributes["spare"])
def assemble(cells, low=-1.2):
    """Joins each group into its node, hangs the fires, flags and moving parts under it, counts, shades."""
    node = {}; keys = {}; t0 = time.time()
    for g, L in sorted(P_.items()): o = join(L, g); gild(o) if any(m.name == "metal" for m in o.data.materials) else None; node[g] = cull(strip_down(o, -.8), 36, .003) if "--quick" not in sys.argv else o
    for g, nm, L, at in FIRES:
        o = join(L, nm); pivot(o, at); parent(o, node[g]); ph = random.Random(nm).uniform(0, 6); keys[o] = {"scale": [(T*i/16, (1, 1, 1+.20*math.sin(2*math.pi*3*i/16+ph)+.10*math.sin(2*math.pi*5*i/16+ph*2))) for i in range(17)]}
    return node, keys, t0
def red_flag(at, par, name, ph, l=.74, h=.285):
    o, k = CP.flag(at, l, h, par=par, name=name, T=1.6, ang=300, ph=ph)
    for q in [o]+list(o.children_recursive):
        for x in q.data.color_attributes["Col"].data:
            c = x.color
            if c[2] > c[0]: x.color = (*mul("c2281f", .75+.5*c[2]), 1)
    return {q: {c: s[:-1]+[(t+1.6, v) for t, v in s] for c, s in ch.items()} for q, ch in k.items()}
def counts():
    n = {r: 0 for r in range(1, 5)}
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            for r in n: a, b = span(o); n[r] += tri(o) if a <= r <= b else 0
    print("NOTE triangles at each rank", n, "in the file", sum(tri(o) for o in bpy.context.scene.objects if o.type == "MESH"), flush=True)
def castle():
    R = random.Random(12); P_.clear(); FIRES.clear()
    six = lambda f, *a, skip=None: [safe(f, i, *a) for i in range(6) if i != skip]; y = RW*AP
    add("R1_4", safe(ground, R)); add("R1_1", safe(raw_wall, R), safe(smithy, R), safe(forge_yard, R)); add("R1_2", safe(yard, R)); add("R2_2", safe(hall, R), safe(gate_teeth), *six(tower_fire)); add("R2_4", *six(curtain, R, skip=1), *six(tower, R), safe(gatehouse, R))
    add("R3_4", safe(hold, R), *[turn([place(o, scale=.92) for o in safe(stone_smith, a)], a, y-.17, .91) for a in (30, 150, 210, 330)]); add("R3_3", safe(crown_roof, R), *six(tower_cap)); add("R4_4", safe(peak, R), safe(beast, R), safe(wing, -1), safe(wing, 1), safe(splendour, R), *six(tower_helm)); FIRES.append(("R4_4", "Smoke4", blaze(HEART+V((0, .06, .50)), .54, 1.0, 3), HEART+UP*.45))
    if "--count" in sys.argv:
        for g, L in P_.items(): print("NOTE", g, sum(tri(o) for o in L))
    node, keys, t0 = assemble([(0, 0)])
    pole = lambda p, l: repaint(tube([p, p+UP*l], [.022, .016], IRON, 5), brass)
    F = [("R1_1", V((.86, -.22, 1.30)), .62, "Flag1")]+[("R3_3", V((*hx(RW, 60*i)[:2], 2.62)), .62, "Flag3%s" % "abc"[k]) for k, i in enumerate((1, 4, 5))]+[("R4_4", V((*hx(RW, 60*i)[:2], 3.30)), .66, "Flag4%s" % "ab"[k]) for k, i in enumerate((4, 5))]+[("R2_2", V((*(V((s*.66, y, 1.40)))[:3],)), .74, "Flag2%s" % "ab"[s > 0]) for s in (-1, 1)]
    for k, (g, p, l, nm) in enumerate(F): node[g] = join([node[g], pole(p, l)], g); keys.update(red_flag(p+UP*(l-.16), node[g], nm, -.9*k))
    # ---- what lives at the last rank
    h = join(ember_ball(.64, .85, .78), "Heart"); place(h, HEART); pivot(h, HEART); parent(h, node["R4_4"]); keys[h] = {"scale": [(T*i/8, 1+.045*math.sin(2*math.pi*2*i/8)) for i in range(9)]}
    st = []          # what the star is to the Marshal: a band of iron with burning runes that turns round the heart
    for i in range(8): st += [place(o, tuple(at_(O2, .70, 45*i)), (0, 0, 45*i-90)) for o in (place(repaint(cbox((.40, .045, .25), (0, 0, -.125), ch=.012), iron), rot=(0, 0, 0)), place(rune(i % 4, .155, .032, "glow_eye"), (0, .026, 0)))]
    st = join(st+[round_band([(.70, .105), (.765, .115), (.765, .145), (.70, .155)], 16, 0, brass), round_band([(.70, -.155), (.765, -.145), (.765, -.115), (.70, -.105)], 16, 0, brass)], "Star"); at = V((HEART.x, HEART.y, 3.10)); place(st, at); pivot(st, at); parent(st, node["R4_4"]); keys[st] = {"rot": [(T*k/24, (0, 0, 180*k/24)) for k in range(25)], "loc": [(T*k/8, (0, 0, .03*math.sin(2*math.pi*k/8))) for k in range(9)]}
    u, j = skull(); k = (1.68, 1.40, 1.46); K = Matrix.Diagonal(k); tilt = (-20, 0, 0); at = V((0, 1.40, 3.66)); rot = Euler([math.radians(a) for a in tilt]).to_matrix(); sk = join(u, "Skull"); place(sk, at, tilt, k); pivot(sk, at); parent(sk, node["R4_4"]); hinge = at+rot @ (K @ V((0, .06, -.15))); jw = join(j, "Jaw"); place(jw, hinge, (tilt[0]-20, 0, 0), k); pivot(jw, hinge); parent(jw, sk)
    m0 = at+rot @ (K @ V((0, .34, -.15))); br = join([EP.flame(m0, rot @ V((0, 1, -.10)), .17, 1.10, .05, "glow_fire", 7, 2), EP.flame(m0, rot @ V((0, 1, -.10)), .10, .78, .05, "glow_eye", 6, 3)], "Breath"); pivot(br, m0); parent(br, sk)
    keys[sk] = {"rot": [(T*i/8, (2.0*math.sin(2*math.pi*i/8), 0, 0)) for i in range(9)]}; keys[jw] = {"rot": [(T*i/8, (4*math.sin(2*math.pi*i/8+1)-4*math.sin(1), 0, 0)) for i in range(9)]}; keys[br] = {"scale": [(T*i/16, 1+.12*math.sin(2*math.pi*3*i/16)) for i in range(17)]}
    clip("idle", T, keys, loop=True); counts(); shade_ranks([(0, 0)]+[tuple(hx(3**.5, 60*k+30)[:2]) for k in range(6)]); print("NOTE shaded after %.0f s" % (time.time()-t0), flush=True); export("towers", "castle_thane")
# ================================================================ the ally's house: a forge hall, one long roof across two hexagons, on the third a porch with the anvil
def porch(z, R, seed=1):
    """The porch before the hall: two thick posts, a copper roof as wide as the smith needs. Its front looks to +Y; the anvil stands before it in the open."""
    b = []; y0, y1 = .10, .74
    for s in (-1, 1): b += [dblock(.19, .19, z-.02, (s*.52, y1-.06, .10), STONE, ch=.028, seed=seed+s), dblock(.27, .25, .09, (s*.52, y1-.06, z+.07), BAS, ch=.02, seed=seed+s+3)]
    b.append(cbox((1.30, .13, .12), (0, y1-.06, z+.15), lambda p, n: mul("7c4f2b", 1.25 if n.z > .5 else .85), ch=.018)); return b+[place(o, (0, (y0+y1)/2, 0), (0, 0, 90)) for o in gabled(1.20, y1-y0, z+.25, .34, 2, 2, seed, .08)]
def seat_parts(R):
    """In its own frame: porch and front to +Y, the hall lies along X; hexagon middles at (0, 1) and (+-.866, -.5)."""
    c = (0, -.42); W = lambda w, d, z0, z1, rows, seed, bw=.42: ring_wall(DW.octo(w, d, .16, c), DW.octo(w-.06, d-.06, .16, c), z0, z1, rows, bw, seed, lo=True, **W_); back_ = lambda o, x, z, h: place(o, (x, c[1]-h, z), (0, 0, 180)); G = {}
    # level 1: a low hall of raw blocks, a chimney, the anvil in the open under a plank roof
    G["R1_4"] = [W(2.36, 1.00, .10, .74, 2, 3)]+[place(o, (0, 1.24, .12), (0, 0, 14)) for o in anvil(1.75)]+[place(win(.14, .26), (x, c[1]+.54, .30)) for x in (-.92, .92)]+[back_(win(.14, .26), x, .30, .54) for x in (-.62, 0, .62)]+[place(o, (0, c[1]+.50+DOOR, .46)) for o in round_door(.27, 3, 9, .10, sign=False)]
    G["R1_1"] = [place(o, (0, c[1], 0)) for o in gabled(1.02, 2.26, .74, .40, 3, 9, 4, pal=OAK)]+[cbox((.09, .09, .74), (s*.52, .66, .10), "6b4327", ch=.012) for s in (-1, 1)]+[place(cbox((.235, .76, .045), ((k-2)*.245, 0, 0), mul("8f6038", (1.0, .82, 1.12, .9, 1.04)[k]), ch=.010), (0, .44, .88), (-12, 0, 0)) for k in range(5)]+keg((-.60, .98, .12), .11, .24)
    # level 2: porch of stone and copper, a red cloth, ingots
    G["R2_4"] = porch(.66, R, 5)+ingots((.52, 1.06, .12), 3, 2)+keg((-.60, .98, .12), .11, .24)
    G["R2_2"] = [place(o, (0, c[1], 0)) for o in gabled(1.06, 2.30, .80, .46, 2, 5, 6)]+[DW.slab(DW.octo(2.42, 1.06, .16, c), .73, .08, BAS)]+[back_(o, x, .72, .53) for x in (-.31, .31) for o in red_cloth(.26, .46, 3, x > 0)]
    # level 3: a second storey with lit windows, brass on the posts, the hammer on the gable
    G["R3_4"] = [DW.slab(DW.octo(2.44, 1.08, .16, c), .73, .09, BAS), W(1.62, .86, .80, 1.28, 1, 8, .40)]+[back_(win(.17, .28, "window"), x, .93, .47) for x in (-.45, 0, .45)]+[back_(o, x, .74, .55) for x in (-.62, .62) for o in red_cloth(.34, .52, 3)]+[place(o, (0, .82, 1.08)) for o in hammer_sign(1.25, .06)]
    for s in (-1, 1): G["R3_4"] += [place(o, (s*.80, c[1], 0), (0, 0, 0 if s < 0 else 180)) for o in lean_to(.40, 1.06, .82, 1.10, 14+s)]
    G["R3_3"] = [place(o, (0, c[1], 0)) for o in gabled(.94, 1.60, 1.30, .44, 2, 4, 9)]
    # level 4: the roof's ridge is a dragon of iron, a forge heart burns in an iron crown between two chimneys, brass and runes
    G["R4_4"] = [place(o, (0, c[1], 0)) for o in gabled(.94, 1.60, 1.30, .44, 2, 4, 9)]+[place(round_band([(.33, 1.66), (.43, 1.70), (.43, 1.83), (.33, 1.87)], 8, .5, brass), (0, c[1], 0)), place(cbox((.58, .58, .34), (0, 0, 1.46), iron, ch=.03), (0, c[1], 0)), repaint(tube([(-.92, c[1], 1.815), (.92, c[1], 1.815)], [.06, .06], BM, 5), brass), repaint(tube([(0, .02, 1.29), (0, .86, 1.29)], [.06, .06], BM, 5), brass)]
    for k in range(4): a = 90*k+45; q = lambda r, z: at_(c, r, a, z); G["R4_4"].append(repaint(tube([q(.40, 1.78), q(.50, 2.02), q(.46, 2.24), q(.50, 2.44)], [.058, .052, .040, 0], IRON, 5), brass))
    G["R4_4"] += [back_(rune(i+2, .17, .026, "glow_fire"), x, .60, .525) for i, x in enumerate((-.31, .31))]
    for s in (-1, 1): G["R4_4"] += [repaint(tube([(s*.88, c[1], 1.78), (s*1.06, c[1], 1.86), (s*1.16, c[1], 2.10)], [.07, .055, 0], BM, 5), brass)]+[dblock(.20, .20, .13, (s*.60, 1.38, .12), STONE, ch=.018, seed=3+s)]+[place(o, (s*.60, 1.38, .25)) for o in keg_bowl(.13)]+tongue((s*.60, 1.38, .35), .95, 4+s)
    F = []
    for g, nm, x, k, z, n in (("R1_2", "Smoke1", .80, .46, 1.62, 3), ("R3_4", "Smoke3a", 1.00, .46, 1.98, 3), ("R3_4", "Smoke3b", -1.00, .40, 1.78, 3)):
        q, f = chimney(x, c[1]-.10, k, .60 if g != "R1_2" else .10, z, n, 5); G.setdefault(g, []).extend(q); F.append((g, nm, f, V((x, c[1]-.10, z+.03))))
    return G, F, c
def lean_to(l, w, z0, z1, seed):
    """The lower roof beside the raised middle: one slope falling to -X."""
    mb = MB(); A, B, C, D = V((-l-.06, w/2+.06, z0)), V((-l-.06, -w/2-.06, z0)), V((.02, -w/2-.06, z1)), V((.02, w/2+.06, z1)); sheets(mb, A, B, C, D, 2, 3, random.Random(seed)); wl = MB()
    for s in (1, -1): wl.face((V((-l, s*w/2, z0-.05)), V((.02, s*w/2, z0-.05)), V((.02, s*w/2, z1-.02))), STONE, (0, s, 0))
    return [spare(mb.obj()), wl.obj()]
def seat():
    """seat_thane.glb on the ground "seat_thane" of art/shapes.py: three hexagons round a corner, its front (the porch) 30 degrees right of north."""
    R = random.Random(4); P_.clear(); FIRES.clear(); G, F, c = seat_parts(R); a = -30
    for g, L in G.items(): add(g, L)
    FIRES.extend(F); heart_ = ember_ball(.40, .86, .72, 8, -.5); FIRES.append(("R4_4", "Smoke4", blaze((c[0], c[1]+.03, 2.42), .32, .60, 5, 2), V((*c, 2.40))))
    if "--count" in sys.argv:
        for g, L in P_.items(): print("NOTE", g, sum(tri(o) for o in L if o))
    for L in P_.values(): [place(o, rot=(0, 0, a)) for o in L]
    rot = Matrix.Rotation(math.radians(a), 3, "Z")
    for i, (g, nm, L, at) in enumerate(FIRES): [place(o, rot=(0, 0, a)) for o in L]; FIRES[i] = (g, nm, L, rot @ at)
    node, keys, t0 = assemble([]); h = join(heart_, "Heart"); at = rot @ V((*c, 2.10)); place(h, at); pivot(h, at); parent(h, node["R4_4"]); keys[h] = {"scale": [(T*i/8, 1+.05*math.sin(2*math.pi*2*i/8)) for i in range(9)]}
    p = rot @ V((-1.02, c[1], .74)); node["R1_4"] = join([node["R1_4"], repaint(tube([p, p+UP*1.55], [.024, .016], IRON, 5), brass)], "R1_4"); keys.update(red_flag(p+UP*1.42, node["R1_4"], "Flag", 0, .56, .22))
    C = shapes.centres("seat_thane"); inv = rot.transposed(); foot = dfoot("seat_thane", lambda x, y: (lambda q: abs(q.x) < 1.16 and abs(q.y-c[1]) < .48)(inv @ V((x, y, 0)))); foot.name = "R1_4_Foot"
    clip("idle", T, keys, loop=True); counts(); shade_ranks(C); foot.name = "Foot"; print("NOTE shaded after %.0f s" % (time.time()-t0), flush=True); export("towers", "seat_thane")
# ================================================================ pictures, read back from the .glb: all four ranks side by side
def photo(name, target, dist, res, samples, night, pitch=52):
    """The game's camera and sun. On the graphics card unless the owner plays, then on the processor: seconds instead of a minute each."""
    import subprocess
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.view_settings.view_transform = "Standard"; s.render.resolution_x, s.render.resolution_y = res; s.cycles.device = "CPU"; s.render.threads_mode = "FIXED"; s.render.threads = 4
    if "league" not in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace", creationflags=0x08000000).stdout.lower():
        try:
            p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "CUDA"; p.get_devices()
            for d in p.devices: d.use = d.type == "CUDA"
            s.cycles.device = "GPU"
        except Exception as e: print("NOTE on the processor", e)
    w = s.world or bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.09, .13, .32, 1) if night else (.55, .70, .95, 1); b.inputs[1].default_value = .42 if night else .85
    for e, rot, c in ((.75 if night else 3.0, (44, 0, -38), (.62, .74, 1) if night else (1, .93, .80)), (.25 if night else .5, (62, 0, 150), (.7, .8, 1))):
        l = bpy.data.lights.new("l", "SUN"); l.energy = e; l.color = c; l.angle = .03; o = bpy.data.objects.new("_l", l); o.rotation_euler = [math.radians(a) for a in rot]; s.collection.objects.link(o)
    for m in bpy.data.materials:          # the game's fire is less bright than the workshop's: else all of it burns out to yellow
        if m.name.startswith("glow_"):
            for n in m.node_tree.nodes:
                for i in n.inputs:
                    if i.name in ("Strength", "Emission Strength"): i.default_value = 1.25 if "window" in m.name or "eye" in m.name else 1.7
    c = bpy.data.cameras.new("c"); c.lens = 60; o = bpy.data.objects.new("_c", c); p = math.radians(pitch); q = V(target); o.location = q+V((0, -math.cos(p), math.sin(p)))*dist; o.rotation_euler = (q-o.location).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(o); s.camera = o
    s.render.filepath = os.path.join(kit.ROOT, "art", "shots", name+".png"); bpy.ops.render.render(write_still=True)
def show(who, kinds):
    for kind in (kinds or "day").split(","):
        reset(); [mat(k) for k in ["vc", "metal"]+["glow_"+g for g in GLOW]]; bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, "towers", who+".glb")); src = list(bpy.context.scene.objects)
        for o in src:
            if o.type == "MESH":
                o.data.color_attributes[0].name = "Col"
                for i, m in enumerate(o.data.materials): o.data.materials[i] = mat(m.name.split(".")[0])
            if o.animation_data:
                for tr in o.animation_data.nla_tracks: tr.mute = False
        bpy.context.scene.frame_set(4); bpy.context.view_layer.update(); small = who.startswith("seat"); gap = 4.4 if small else 7.0; made = []; ranks = [int(c) for c in OPT.get("ranks", "1234")]
        a = math.radians({"front": 180, "side": 60, }.get(kind.replace("night_", ""), 0))
        for i, r in enumerate(ranks):
            x = (i-(len(ranks)-1)/2)*gap
            for o in src:
                q = o
                while q.parent: q = q.parent
                nm = q.name.split(".")[0]
                if o.type != "MESH" or nm[0] == "R" and not int(nm[1]) <= r <= int(nm[3]): continue
                c = bpy.data.objects.new("s", o.data); c.matrix_world = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(a, 4, "Z") @ o.matrix_world; bpy.context.scene.collection.objects.link(c); made.append(c)
            C = [(0, 0)]+[tuple(hx(3**.5, 60*k+30)[:2]) for k in range(6)] if not small else shapes.centres(who)
            for cx, cy in C: p = Matrix.Rotation(a, 3, "Z") @ V((cx, cy, 0)); g = lathe([(.97, -.5), (.985, -.03), (.955, -.004)], (p.x+x, p.y, 0), lambda c, n: mul("grass", 1.0 if n.z > .5 else .5), 6, bevel=0)
        for o in src: bpy.data.objects.remove(o)
        g = box((80, 60, .1), (0, 0, -.36), "5b7d3a", bevel=0); w = gap*len(ranks); res = (min(1600, 400*len(ranks)+(0 if len(ranks) > 2 else 300)), 560 if len(ranks) > 1 else 640); f = 60/36
        photo("%s_%s" % (who, kind)+OPT.get("ranks", "").replace("1234", ""), (0, .15, .9 if small else 1.75), w*f*float(OPT.get("zoom", 1.06)), res, int(OPT.get("n", 24)), "night" in kind, 24 if "low" in OPT else 52); print("OK", "art/shots/%s_%s.png" % (who, kind), flush=True)
ALL_ = dict(castle=castle, seat=seat, show_castle=lambda: show("castle_thane", OPT.get("show", "day")), show_seat=lambda: show("seat_thane", OPT.get("show", "day")))
if __name__ == "__main__":
    for n in OPT.get("only", "castle").split(","): RND.seed(7); reset(); safe(ALL_[n])
