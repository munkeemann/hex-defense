"""The Red Thane on his hill, and what his two powers put on the land: the powder keg and the war drums.
   python art/build.py thane.py --only=thane [--film] [--look] [--icons]        python art/build.py thane.py --only=keg,frenzy
He faces +Y, his right hand is +X, like everybody in units.py; clips idle and cast."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import *
IR, IL, ID = "2f2a33", "565060", "1d1a21"; RD, RL, RK = "a82420", "cf3a2a", "6f1719"; BR, BL_ = "d79a35", "f6cf6c"
H, HL, HD = "d9481a", "f47c2c", "a8300f"; K1, K2 = "f0b48c", "cf8a60"; GO = "f3c44e"; FU, FL, FD = "7d6350", "a88b6c", "56412f"
def braid(pts, r0, r1, n, turn=0.0):
    """plaits: lobes that lie over each other left and right, down a line of points; a ring of gold is put on by hand"""
    P = [Vector(p) for p in pts]; out = []
    def at(t): x = t*(len(P)-1); i = min(int(x), len(P)-2); return P[i].lerp(P[i+1], x-i)
    for k in range(n):
        t = (k+.5)/n; c = at(t); r = r0+(r1-r0)*t; s = 1 if k % 2 else -1; d = (at(min(1, t+.05))-at(max(0, t-.05))).normalized(); side = Vector((math.cos(turn), math.sin(turn), 0))
        o = ball(r, (0,0,0), (H, HL)[k % 2], (1.0, .80, 1.35), 1); q = d.to_track_quat("Z", "Y").to_euler(); o = place(o, (0,0,0), (0, 26*s, 0)); out.append(place(o, c+side*(.34*r*s), [D_(a) for a in q]))
    return out
def band(at, r, h=.022, rot=(0,0,0)): return place(lathe([(r*.86,-h),(r*1.12,-h*.8),(r*1.12,h*.8),(r*.86,h)], (0,0,0), GO, 10, bevel=0, kind="metal"), at, rot)
def plate(o, y, pal, at, rot=(0,0,0), bend=1.6, th=.014): return stack(o, [(1,0),(1,th),(.86,th*1.5),(.80,th*1.3)], pal, "metal", at, rot, bend)
def hammer():
    """a smith's hammer for one hand, haft along Z through the grip; its head has just come out of the fire"""
    h = [tube([(0,0,-.13),(0,0,.27)], [.017,.019], "4a2d20", 8), *[tube([(0,0,z),(0,0,z+.022)], [.023,.023], "8f3a22", 8) for z in (-.085,-.045,-.005,.035)], lathe([(.014,-.02),(.030,0),(.030,.028),(.018,.045)], (0,0,-.158), BR, 8, bevel=0, kind="metal"), lathe([(.024,0),(.036,.010),(.036,.030),(.024,.04)], (0,0,.200), BR, 8, bevel=0, kind="metal")]
    z = .325; q = lambda s: [(-s,-s*.72),(-s*.72,-s),(s*.72,-s),(s,-s*.72),(s,s*.72),(s*.72,s),(-s*.72,s),(-s,s*.72)]          # its faces look forward and back
    h += [stack(q(.070), [(1,-.085),(1,.085)], [IR,IR,IR], "metal", (0,0,z)), stack(q(.088), [(.86,.078),(1,.092),(1,.140),(.86,.156)], [IL,IL,"6c6474",IL,IL], "metal", (0,0,z)), stack(q(.088), [(.86,-.156),(1,-.140),(1,-.092),(.86,-.078)], [IL,IL,"6c6474",IL,IL], "metal", (0,0,z))]
    h += [stack(q(.0935), [(1,y),(1,y+.014)], ["ffffff"]*3, "glow_ember", (0,0,z)) for y in (.150,-.164)] + [stack(q(.062), [(1,y),(.8,y+d)], ["ffffff"]*3, "glow_fire", (0,0,z)) for y, d in ((.164,.008),(-.164,-.008))]          # both faces glow, hottest in the middle
    h += [stack(hexo(.030,.036), [(1,0),(.7,.008)], ["ffffff"]*3, "glow_ember", (s*.070,0,z), (0,0,-90*s)) for s in (1,-1)] + [stack(hexo(.044,.050), [(1,-.004),(1,.004)], [BR]*3, "metal", (s*.069,0,z), (0,0,-90*s)) for s in (1,-1)]
    return h
def thane():
    reset()
    # ---- the head: broad, a nose like a knuckle, brows that shade the eyes, hair swept back under a crown of iron and brass
    head = [loft([(-.05,.05,(.05,.05),0,.01),(-.01,.098,(.098,.085),0,.008),(.045,.118,(.112,.108),0,.004),(.10,.118,(.112,.118)),(.155,.108,(.100,.115)),(.20,.075,(.07,.085)),(.22,.02,.02)], K1, 12, sq=2.3),
        tube([(0,.095,.105),(0,.136,.066),(0,.140,.044)], [.022,.034,.022], mix(K1,"d2603f",.38), 7), *both(ball(.019, (.026,.120,.050), mix(K1,"d2603f",.30), detail=1)),
        *both(ball(.034, (.066,.090,.050), mix(K1,"d2603f",.28), (1.1,.8,.8), 1), bx((.036,.012,.020), (.046,.108,.088), "f6f1e6", (0,0,-14), 0), bx((.018,.012,.020), (.043,.114,.088), "3d7a4a", (0,0,-12), 0), bx((.050,.014,.012), (.047,.110,.101), K2, (0,-6,-14), 0),
            tube([(.012,.122,.110),(.046,.128,.126),(.084,.104,.128),(.108,.074,.108)], [.012,.021,.017,0], H, 6),
            loft([(-.028,.012,.022),(0,.020,.032),(.030,.012,.022)], K2, 6, loc=(.126,-.005,.075))),
        # mane
        loft([(.10,.120,(.02,.128),0,-.022),(.14,.128,(.085,.136),0,-.012),(.19,.118,(.104,.128),0,-.006),(.235,.080,(.078,.090),0,-.008),(.256,.02,.02,0,-.01)], H, 12, sq=2.2),
        *[tube([(x*.7,.094,.168),(x*.9,.070,.232),(x*1.05,-.01,.262-1.6*x*x),(x*1.2,-.095,.215),(x*1.3,-.140,.115),(x*1.35,-.150,.0),(x*1.25,-.160,-.095)], [.010,.030,.036,.038,.036,.030,0], c, 6) for x, c in ((-.092,H),(-.055,HL),(-.018,H),(.020,HL),(.057,H),(.092,HD))],
        *both(tube([(.112,.040,.150),(.134,.022,.080),(.132,.022,.010),(.120,.030,-.05)], [.020,.028,.026,0], HD, 6)),
        # crown: a band of black iron between brass, five low merlons, an ember in the middle one
        loft([(.146,.128,(.112,.134),0,-.006),(.150,.135,(.119,.141),0,-.006),(.158,.135,(.119,.141),0,-.006),(.186,.133,(.117,.139),0,-.006),(.194,.133,(.117,.139),0,-.006),(.198,.124,(.108,.130),0,-.006)], None, 12, "metal", sq=2.2, pal=[BR,BR,IR,BR,BR]),
        *[place(bx((.044,.018,.040), (0,0,0), BR, bevel=.005, taper=(.72,.8), kind="metal"), (.130*math.cos(R_(a)), (.114 if a > 0 and a < 180 else .134)*math.sin(R_(a))-.006, .190), (0,0,a-90)) for a in (38,142,-20,200)], bx((.058,.020,.060), (0,.110,.186), BR, (4,0,0), .006, (.7,.8), "metal"), stack([(0,.022),(.016,0),(0,-.022),(-.016,0)], [(1,0),(.4,.012)], ["ffffff"*2], "glow_ember", (0,.122,.206), (4,0,0))]
    # ---- the beard, the pride of his house: a full mass, a moustache over it, three braids with rings of gold
    beard = [loft([(-.150,.060,(.040,.02),0,.098),(-.105,.105,(.070,.04),0,.080),(-.045,.132,(.082,.06),0,.056),(.010,.134,(.072,.07),0,.034),(.055,.126,(.034,.06),0,.022)], lambda c, n: col((H, HL, HD)[int((math.degrees(math.atan2(c.y, c.x))+360)//18) % 3]), 14, sq=2.2),
        *both(tube([(.004,.140,.030),(.040,.146,.022),(.078,.128,-.006),(.104,.108,-.050),(.112,.108,-.095)], [.018,.026,.024,.017,0], HL, 7)), stack([(-.026,.006),(-.016,-.010),(.016,-.010),(.026,.006)], [(1,-.02),(1,.004)], ["6d2a20"], loc=(0,.128,.008)),
        *braid([(0,.150,-.105),(0,.172,-.20),(0,.170,-.30),(0,.160,-.385)], .050, .036, 7), band((0,.160,-.390), .040), tube([(0,.160,-.395),(0,.164,-.430),(0,.158,-.475)], [.026,.034,0], HL, 7), band((0,.156,-.130), .052),
        *[q for s in (1,-1) for q in braid([(s*.078,.128,-.095),(s*.106,.140,-.185),(s*.114,.132,-.275)], .036, .026, 5)+[band((s*.115,.131,-.280), .030, .017), tube([(s*.115,.131,-.285),(s*.117,.133,-.312),(s*.115,.128,-.350)], [.018,.024,0], H, 6)]]]
    N = (0,.025,.775); head = grp(head, N, scale=1.12); beard = grp(beard, N, scale=1.12)
    # ---- the body: a barrel in black iron, red plates on it, brass where they meet
    body = [loft([(.335,.190,(.170,.150)),(.40,.222,(.205,.170)),(.50,.238,(.215,.175)),(.60,.245,(.190,.170)),(.68,.215,(.150,.150)),(.735,.13,.12)], IR, 14, "metal", sq=2.3),
        stack([(-.185,.10),(-.09,.135),(0,.115),(.09,.135),(.185,.10),(.170,-.03),(.085,-.125),(0,-.150),(-.085,-.125),(-.170,-.03)], [(1,0),(1,.014),(.90,.024),(.86,.020),(.20,.042)], [BR,BR,BR,BL_,RD,RL], "metal", (0,.178,.590), bend=1.9),
        *[loft([(z,.226+.004*i,.206),(z+.005,.236+.004*i,.214),(z+.034,.234+.004*i,.212),(z+.039,.224+.004*i,.202)], None, 14, "metal", sq=2.3, pal=[BR,RD,IL]) for i, z in enumerate((.425,.468))],
        loft([(.345,.218,.196),(.351,.230,.208),(.405,.232,.210),(.411,.220,.198)], None, 14, "metal", sq=2.3, pal=[BR,"5a3322",BR]), stack(hexo(.066,.056,True), [(1,0),(1,.020),(.82,.030),(.76,.022)], [BR,BR,BL_,ID,ID], "metal", (0,.200,.378)), stack([(0,.034),(.024,.0),(.013,-.028),(-.013,-.028),(-.024,.0)], [(1,0),(.5,.012)], ["ffffff"*2], "glow_ember", (0,.222,.378)),
        *rivets([(.208*math.cos(R_(a))*1.10, .198*math.sin(R_(a))*1.05, .378) for a in (28,52,128,152)], .012, BL_), tube([(0,0,.70),(0,.015,.80)], [.10,.09], K2, 8)]
    # the fur of a cave bear about his shoulders: tufts in two rows, light over dark
    fur = [loft([(.655,.225,(.150,.175),0,-.012),(.69,.262,(.172,.205),0,-.012),(.735,.235,(.150,.190),0,-.012),(.765,.150,(.105,.130),0,-.010)], FU, 14, sq=2.1)]
    for row, (z, rx, ry, L_, cs, n) in enumerate(((.690,.232,.180,.120,(FD,FU),19),(.735,.190,.150,.115,(FL,FU),17))):
        for i in range(n):
            a = 125+290*(i+.5*(row % 2))/n; c, s = math.cos(R_(a)), math.sin(R_(a)); R = random.Random(i+50*row); l = L_*R.uniform(.85,1.15); p = Vector((rx*c, ry*s-.012, z)); o = Vector((c*.62, s*.62, -.62+R.uniform(-.1,.1)))
            fur.append(tube([p-o*.02+Vector((0,0,.012)), p+o*l*.45+Vector((0,0,.020)), p+o*l], [.036,.032,0], cs[i % 2], 5))
    # ---- legs and skirts: planted wide
    def leg(s, y, yaw):
        g = [tube([(0,0,.06),(.010,.008,-.05),(.012,.010,-.13)], [.092,.086,.070], "3d2226", 8), loft([(-.275,.062,.066,.014,-.006),(-.262,.074,.080,.014,-.006),(-.150,.082,.088,.013,.002),(-.125,.080,.086,.012,.004),(-.115,.068,.074,.012,.004)], None, 10, "metal", pal=[BR,IR,IR,BR]), stack([(-.054,.03),(0,.075),(.054,.03),(.046,-.035),(0,-.066),(-.046,-.035)], [(1,0),(1,.014),(.84,.022),(.3,.036)], [BR,BR,BL_,RD,RL], "metal", (.012,.084,-.120), bend=2.6),
            loft([(-.085,.050,.056,0,.056),(-.03,.064,.070,0,.070),(.05,.070,.056,0,.056),(.11,.060,.042,0,.042),(.15,.036,.028,0,.028)], IR, 8, "metal", "y", sq=3.0, loc=(.014,-.010,-.330)), bx((.128,.046,.074), (.014,.105,-.330), BR, (-8,0,0), .008, (.82,.7), "metal"), bx((.140,.225,.022), (.014,.026,-.332), ID, bevel=0)]
        return grp([mir(o) for o in g] if s < 0 else g, (s*.118,y,.330), (0,0,yaw))
    tab = [(-.082,0),(.082,0),(.094,-.150),(0,-.215),(-.094,-.150)]
    tas = [(-.080,0),(.080,0),(.094,-.105),(.025,-.140),(-.070,-.110)]
    legs = leg(1,-.030,-20)+leg(-1,.035,16)+[loft([(.235,.185,.150),(.29,.205,.175),(.36,.212,.190)], "3d2226", 12), stack(tab, [(1,0),(1,.012),(.86,.016)], [BR,BR,BR,RD], loc=(0,.196,.350), rot=(8,0,0)), stack([(0,.05),(.030,.012),(.016,-.045),(-.016,-.045),(-.030,.012)], [(1,0),(1,.008)], [BR], "metal", (0,.222,.245), (8,0,0)), stack(tab, [(1,0),(1,.012)], [RK], loc=(0,-.178,.350), rot=(8,0,180)),
        *both(*[plate(tas, 0, [BR,BR,BR,BL_,IR if i % 2 else RD], (.200*math.cos(R_(a))+.014,.182*math.sin(R_(a)),.358), (16,0,a-90)) for i, a in enumerate((44,0,-44))])]
    # ---- arms
    def pauld(): return [dome(.122, .112, IR, 12, BR, th=.022), loft([(-.110,.092,.098),(-.102,.102,.108),(-.050,.112,.118),(-.040,.104,.110)], None, 10, "metal", pal=[BR,RD,BR]), stack([(-.066,-.012),(.066,-.012),(.046,.044),(0,.082),(-.046,.044)], [(1,-.014),(1,.008),(.8,.014)], [BR,BR,BL_,RD], "metal", (.040,0,.082), (-26,0,-90)), *rivets([(.118*math.cos(R_(a)),.118*math.sin(R_(a)),.006) for a in (-60,-20,20,60)], .013, BL_, (1,0,0))]
    P0, E0, H0 = (.262,.0,.640), (.330,-.030,.500), (.334,.105,.430)
    up = lambda: [tube([(0,0,.01),(.034,-.014,-.075),(.068,-.030,-.140)], [.074,.078,.064], "7c1d1d", 8)]
    fo = lambda: [tube([(0,0,0),(.003,.090,-.047)], [.058,.050], "7c1d1d", 8), loft([(-.128,.046,.046),(-.120,.058,.058),(-.040,.070,.070),(-.018,.076,.078),(-.010,.064,.066)], None, 10, "metal", rot=(62,0,0), pal=[BR,IR,IR,BR])]
    hl = Vector(H0)-Vector(E0); m3 = lambda p: (-p[0],p[1],p[2]); G = dict(kind="metal", dark="4a434f")
    foreR = grp(fo()+grp(fist(.062, IR, (90,0,0), **G), tuple(hl)), E0); armR = grp(up()+grp(pauld(), (.010,0,.020), (0,20,0)), P0)
    armL = grp([mir(o) for o in up()+grp(pauld(), (.010,0,.020), (0,20,0))], m3(P0)); foreL = grp([mir(o) for o in fo()]+grp(fist(.062, IR, (90,0,0), side=-1, **G), (-hl.x,hl.y,hl.z)), m3(E0)); ham = grp(hammer(), H0)
    def cp(z0, z1, w0, w1, y0, y1, b0, b1, f0, f1, trim):          # two lengths of one cloak, meeting at the hinge
        return sheet(lambda u, v: ((u-.5)*(w0+(w1-w0)*v), y0+(y1-y0)*v-(b0+(b1-b0)*v)*(1-(2*u-1)**2)+(f0+(f1-f0)*v)*(-1)**round(u*8), z0+(z1-z0)*v), 8, 4, .016, lambda u, v: (BR if trim and v > .8 else (RL if int(u*8) % 2 else RD)), lambda u, v: RK)
    c1 = cp(.725,.40,.42,.56,-.150,-.215,.050,.070,.006,.015,False); c2 = cp(.406,.035,.558,.68,-.214,-.300,.070,.085,.015,.022,True)
    r = Rig(1.0, {"Legs": (join(legs,"Legs"), None, (0,0,0)), "Body": (join(body+fur,"Body"), None, (0,0,.34)), "Head": (join(head,"Head"), "Body", (0,.01,.78)), "Beard": (join(beard,"Beard"), "Head", (0,.09,.76)), "ArmR": (join(armR,"ArmR"), "Body", P0), "ForeR": (join(foreR,"ForeR"), "ArmR", E0), "Hammer": (join(ham,"Hammer"), "ForeR", H0),
        "ArmL": (join(armL,"ArmL"), "Body", m3(P0)), "ForeL": (join(foreL,"ForeL"), "ArmL", m3(E0)), "CapeU": (join([c1],"CapeU"), "Body", (0,-.150,.725)), "CapeL": (join([c2],"CapeL"), "CapeU", (0,-.235,.405))}, legs="")
    r.hp = {"R": Vector(H0), "L": Vector(m3(H0))}; w = 2*math.pi; hip = (-.262,.125,.440); pl = (-1,-.8,.15); pole = (1,-.6,-.45); H1 = (.352,.150,.520)
    def idle(t):          # breathes deep, the hammer ready before his shoulder, the cloak stirs
        p = t/3.0; b = math.sin(w*p); q = lambda d: math.sin(w*p-d)
        return {"Body": {"loc": (0,0,.005*b), "rot": (1.5+1.3*b, 0, -5+1.2*q(.6))}, "Head": {"rot": (-1.5*q(.5), 0, 7+6*q(1.2))}, "Beard": {"rot": (1.6*q(1.6), 0, 1.6*q(2.0))}, "CapeU": {"rot": (-2-2*q(1.0), 0, 1.3*q(1.7))}, "CapeL": {"rot": (-3-4*q(1.9), 0, 2.2*q(2.5))}, "hands": {"R": ((H1[0],H1[1],H1[2]+.006*q(.8)), pole), "L": (hip, pl)}, "fix": {"Hammer": (-10+1.5*q(.9), 8, 0)}}
    r.bake("idle", 3.0, idle); I = {k: v for k, v in idle(0).items()}
    def cast(t):          # draws the hammer up over his head and brings it down as on an anvil: the blow is there at .52
        g = lambda n, *ks: {"rot": K(t, (0,I[n]["rot"]), *ks, (1.0,I[n]["rot"]))}; h0 = I["hands"]["R"][0]; f0 = I["fix"]["Hammer"]
        return {"Body": {"loc": K(t,(0,(0,0,0)),(.30,(0,-.02,.016),"o"),(.40,(0,-.022,.018)),(.52,(0,.05,-.055),"i"),(.66,(0,.045,-.045)),(1.0,(0,0,0))), "rot": K(t,(0,I["Body"]["rot"]),(.30,(13,0,-20),"o"),(.40,(15,0,-22)),(.52,(-25,0,12),"i"),(.58,(-21,0,10),"o"),(.68,(-23,0,11)),(1.0,I["Body"]["rot"]))},
            "Head": g("Head",(.30,(8,0,16)),(.40,(8,0,16)),(.52,(12,0,-6),"i"),(.68,(10,0,-4))), "Beard": g("Beard",(.30,(5,0,0)),(.42,(6,0,0)),(.56,(20,0,0)),(.68,(2,0,0)),(.80,(6,0,0))), "CapeU": g("CapeU",(.30,(3,0,0)),(.42,(-6,0,0)),(.56,(-30,0,0),"o"),(.74,(-10,0,0))), "CapeL": g("CapeL",(.32,(6,0,0)),(.44,(-8,0,0)),(.60,(-30,0,0),"o"),(.80,(-6,0,0))),
            "hands": {"R": (K(t,(0,h0),(.16,(.38,.02,.62)),(.30,(.30,-.03,.93),"o"),(.40,(.29,-.05,.94)),(.52,(.17,.31,.40),"i"),(.58,(.18,.31,.43),"o"),(.68,(.18,.31,.41)),(1.0,h0)), pole), "L": (K(t,(0,hip),(.30,(-.36,.20,.62),"o"),(.40,(-.37,.21,.63)),(.54,(-.40,-.02,.46),"i"),(.70,(-.38,.0,.46)),(1.0,hip)), pl)},
            "fix": {"Hammer": K(t,(0,f0),(.30,(38,4,0),"o"),(.40,(46,4,0)),(.52,(-104,0,0),"i"),(.58,(-92,0,0),"o"),(.68,(-98,0,0)),(1.0,f0))}}
    r.bake("cast", 1.0, cast)
    if "--faces" in ARGS: faces(); return
    finish("thane", 1.02, [("idle",3.0),("cast",1.0)], (0,.04,.80), .60, gap=1.35, res=512, yaw=203, ip=5)
def faces():
    """his two pictures for the title and the corner of the screen, raw: art/thane_ui.py lays them into their frames"""
    bpy.context.view_layer.update(); shade_all(ao=.45, reach=.5, angle=44, ground=False); sc = bpy.context.scene
    try: sc.render.engine = "BLENDER_EEVEE"
    except TypeError: sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 64; sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"
    try: sc.eevee.use_raytracing = True
    except Exception: pass
    for m in bpy.data.materials:
        q = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        if m.name.startswith("glow_"): q.inputs["Emission Strength"].default_value = 1.0
        elif m.name == "metal": q.inputs["Roughness"].default_value = .34; q.inputs["Metallic"].default_value = .55
    for o in sc.objects:
        if o.type == "MESH": b = o.modifiers.new("b", "BEVEL"); b.width = .0035; b.segments = 2; b.limit_method = "ANGLE"; b.angle_limit = R_(28); b.harden_normals = True
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.42,.46,.62,1); b.inputs[1].default_value = .55
    def sun(d, e, c, a=.05): l = bpy.data.lights.new("l", "SUN"); l.energy = e; l.color = c; l.angle = a; o = bpy.data.objects.new("_l", l); o.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    sun((-.55,-1.0,-.75), 3.3, (1,.90,.76), .1); sun((.25,-1.0,-.12), 1.5, (1,.93,.88), .3); sun((1.0,.75,-.15), 4.0, (1,.38,.12), .1); sun((-.9,.9,-.5), 1.0, (.62,.74,1))          # the day from the left, the forge behind him on the right
    pose("idle", 0.0)
    for n, at, span, yaw, pitch, res in (("hero", (.085,0,.625), 1.30, 203, 4, 1000), ("bust", (.0,.02,.765), .72, 200, 2, 1024)):
        for o in sc.objects:
            if o.name in ("Hammer","ForeR"): o.hide_render = n == "bust"
        c = bpy.data.cameras.new("c"); c.type = "PERSP"; c.lens = 90; o = bpy.data.objects.new("_c", c); y, p = R_(yaw), R_(pitch); d = Vector((math.sin(y)*math.cos(p), -math.cos(y)*math.cos(p), math.sin(p))); t = Vector(at); o.location = t+d*(span*90/36); o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); sc.camera = o
        sc.render.resolution_x = sc.render.resolution_y = res; os.makedirs(os.path.join(SHOTS, "ui"), exist_ok=True); sc.render.filepath = os.path.join(SHOTS, "ui", n+"_thane.png"); bpy.ops.render.render(write_still=True); print("OK", n)
# ------------------------------------------------------------------ the powder keg
def barrel(r, h, n, c1, c2, bulge=1.17):
    """staves around Z, each its own colour, narrower at both ends"""
    return loft([(h*z, r*k, r*k) for z, k in ((0,.80),(.06,.86),(.28,1.08),(.5,bulge),(.72,1.08),(.94,.86),(1,.80))], lambda c, q: col((c1, c2, mix(c1,c2,.5))[int((math.degrees(math.atan2(c.y, c.x))+360+360/n/2)//(360/n)) % 3]), n)
def keg():
    """broad, oak, two red bands and a painted flame; the fuse stands high and burns"""
    reset(); r, h = .40, .84; b = [barrel(r, h, 15, "a86f3c", "7d4f2a")]
    def hoop(z, k, w, c, kind="metal"): return lathe([(r*k*.97,-w),(r*k*1.05,-w*.8),(r*k*1.05,w*.8),(r*k*.97,w)], (0,0,z), c, 20, bevel=0, kind=kind)
    b += [hoop(.045,.86,.040,IR), hoop(h-.045,.86,.040,IR), hoop(.235,1.085,.062,RL,"vc"), hoop(h-.235,1.085,.062,RL,"vc")]
    b += [hoop(z, k, .012, BR) for z, k in ((.165,1.03),(.305,1.125),(h-.165,1.03),(h-.305,1.125))]
    for a in range(0, 360, 90): b += [place(ball(.022, detail=1, color=BL_, kind="metal"), (r*1.145*math.cos(R_(a+18)), r*1.145*math.sin(R_(a+18)), z)) for z in (.235, h-.235)]
    fl = [(0,-.13),(.085,-.10),(.115,-.02),(.075,.055),(.062,.015),(.030,.085),(.0,.165),(-.030,.080),(-.064,.03),(-.080,.065),(-.112,-.02),(-.082,-.10)]
    for a in (0, 120, 240): b.append(place(stack(fl, [(1,-.02),(1,.010)], ["f3b23c"]*3, "vc", (0,r*1.155,h/2), bend=1.0), rot=(0,0,a))); b.append(place(stack(fl, [(.55,-.01,(0,-.03)),(.55,.016,(0,-.03))], [RL]*3, "vc", (0,r*1.155,h/2), bend=1.0), rot=(0,0,a)))
    b += [lathe([(r*.70,0),(r*.70,.006)], (0,0,h-.03), "8a5a31", 15, bevel=0), lathe([(.085,0),(.085,.035),(.055,.055)], (0,0,h-.02), BR, 10, bevel=0, kind="metal"), tube([(0,0,h+.02),(.02,0,h+.09),(.075,.0,h+.125),(.105,0,h+.175)], [.020,.020,.018,.016], "d9c9a0", 6)]
    b += [ball(.038, (.108,0,h+.190), "ffffff", detail=1, kind="glow_fire"), spike((.108,0,h+.19), (.120,0,h+.30), .026, "ffffff", 5, "glow_ember")]
    b += [place(bx((.05,.20,.03), (0,0,0), "4b3023", bevel=0), (.33*math.cos(R_(a)), .33*math.sin(R_(a)), -.012), (0,0,a)) for a in (60,180,300)]          # wedges: it does not roll away
    join(b, "Keg"); done_("keg", .55)
# ------------------------------------------------------------------ the war drums
def frenzy():
    """two great drums on one trestle, their skins to the sky and a little forward, over each a mallet that comes down by itself"""
    reset(); b = []; X = .47; TILT = -14
    for s in (-1, 1):
        r, h = .40, .50; d = [loft([(0,r*.70,r*.70),(.05,r*.80,r*.80),(h*.55,r*1.04,r*1.04),(h-.03,r,r),(h,r*.97,r*.97)], lambda c, q: col((RD, RL)[int((math.degrees(math.atan2(c.y, c.x))+360+12)//24) % 2]), 15), lathe([(r*1.00,-.030),(r*1.085,-.024),(r*1.085,.024),(r*1.00,.034)], (0,0,h-.02), BR, 20, bevel=0, kind="metal"), lathe([(r*.80,0),(r*.88,.006),(r*.88,.04),(r*.82,.046)], (0,0,.03), BR, 20, bevel=0, kind="metal"),
            lathe([(r*.985,0),(r*.96,.030),(0,.036)], (0,0,h), "ecd9b0", 20, bevel=0), lathe([(r*.36,0),(r*.33,.004),(0,.005)], (0,0,h+.035), "b8412c", 14, bevel=0)]
        for k in range(10): a = 36*k; d.append(tube([(r*1.07*math.cos(R_(a)), r*1.07*math.sin(R_(a)), h-.03), (r*1.05*math.cos(R_(a+18)), r*1.05*math.sin(R_(a+18)), h*.55), (r*.88*math.cos(R_(a+18)), r*.88*math.sin(R_(a+18)), .06)], [.011,.011,.011], "f0dfb6", 4))
        b += grp(d, (s*X, .04, .20), (TILT, 0, 0))
    b += [bx((1.72,.12,.10), (0,.30,.10), "5b3a26", bevel=.015), bx((1.72,.12,.10), (0,-.28,.10), "5b3a26", bevel=.015), *both(bx((.13,.78,.10), (.80,0,.0), "6b4527", bevel=.015), bx((.13,.78,.10), (.06,0,.0), "6b4527", bevel=.015)), *both(bx((.14,.03,.115), (.86,.30,.093), BR, bevel=.006, kind="metal"))]
    # behind them a beam between two posts, from which the mallets swing
    PY, PZ = -.48, 1.02
    b += [*both(tube([(.90,-.30,.04),(.90,PY,PZ+.08)], [.055,.048], "6b4527", 8), lathe([(.066,0),(.066,.05)], (.90,PY,PZ+.05), BR, 10, bevel=0, kind="metal"), spike((.90,PY,PZ+.10),(.90,PY,PZ+.24),.050,IR,6,"metal")), place(tube([(-.95,0,0),(.95,0,0)], [.040,.040], "5b3a26", 8), (0,PY,PZ)), stack([(-.20,.0),(.20,0),(.16,-.20),(0,-.30),(-.16,-.20)], [(1,0),(1,.012)], [RD], loc=(0,PY+.02,PZ-.02)), stack([(0,.10),(.062,.03),(.045,-.06),(0,-.09),(-.045,-.06),(-.062,.03)], [(1,0),(1,.010)], [GO], "metal", (0,PY+.032,PZ-.14))]
    join(b, "Drums")
    for s, n in ((1,"ArmR"),(-1,"ArmL")):          # laid on the skin here: thane.gd lifts it and lets it fall
        c = Vector((s*X, PY, PZ)); e = Vector((s*X, .02, .865)); m = [tube([c, e], [.022,.026], "9a6a3c", 7), ball(.105, tuple(e+Vector((0,.03,-.035))), "f0e2c4", (1,1,.92), 2), lathe([(.050,-.045),(.056,-.03),(.056,.03),(.050,.045)], tuple(c), IR, 10, (0,90,0), 0, "metal"), loop(tuple(e+Vector((0,-.075,.02))), .034, .034, .012, RD, 8, 4)]
        pivot(join(m, n), c)
    for o in bpy.context.scene.objects: o.data.transform(Matrix.Scale(.88, 4)); o.location *= .88          # the whole trestle stays on its hexagon
    done_("frenzy", .75)
def done_(n, z):
    bpy.context.view_layer.update(); shade_all(ao=.5, reach=.6, angle=40); export("towers", n)
    for m in bpy.data.materials:
        if m.name.startswith("glow_"): next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .9
    for k, yaw, pit, d in (("",205,24,5.0),("_game",200,52,7.0)): shot(n+k, (0,0,z*.7), d, yaw, pit, (560,560))
ALL_ = dict(thane=thane, keg=keg, frenzy=frenzy)
if __name__ == "__main__":
    for n in next((a[7:].split(",") for a in ARGS if a.startswith("--only=")), list(ALL_)): ALL_[n]()
