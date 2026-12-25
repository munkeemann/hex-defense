"""The signs of the morning choice (game/scripts/choose.gd): what a piece of land is good for, and the small signs in its numbers.
Made with the materials, the camera and the bake of ui.py, whose tools live inside its model(): this file sets its own pieces in there.
  python art/ui_land.py                     all of them (about 40 s)          --only=tag_fork,mini_*
tag_room, _strong, _riches, _wonder, _fork    a hexagon in the colour of its purpose
mini_road, _front, _danger, _turn, _mirror    signs that stay readable at 18 pixels
The pictures of the land itself (land_*.png) are taken in the game: tools/choose.sh faces, then  python art/ui_land.py --faces"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ALL = ["tag_room", "tag_strong", "tag_riches", "tag_wonder", "tag_fork", "tag_bend", "tag_join", "mini_road", "mini_front", "mini_danger", "mini_turn", "mini_mirror"]
if not any(a.startswith("--only=") for a in sys.argv): sys.argv.append("--only="+",".join(ALL))
PIECES = '''
    P_.clear(); ENAMEL.update(kroom="2f7d3a", kstrong="1f5fc0", kriches="b06a12", kwonder="6a35b0", kfork="a8241c", kbend="1c7a80", kjoin="b8860f"); IV = lambda: plain("fff4d8", .5)
    def cut(q, z, h, m, b=.012): P = smoothpath(q); loft([P.ring(0, z, seam=0), P.ring(.002, z+h*.6, seam=0), P.ring(b, z+h, seam=0)], m, cap=True)
    def arrow(pts, w, z, h, m, head=2.3):
        """A flat band along a line with a point at its end."""
        V = [Vector(p) for p in pts]; L = []; R = []; d = (V[-1]-V[-2]).normalized(); end = V[-1]
        for i, p in enumerate(V): t = (V[min(i+1, len(V)-1)]-V[max(i-1, 0)]).normalized(); n = Vector((-t.y, t.x)); L.append(p+n*w/2); R.append(p-n*w/2)
        n = Vector((-d.y, d.x)); q = [end+n*w*head/2, end+d*w*head*.85, end-n*w*head/2] if head else []; ring = R+q[::-1]+L[::-1] if head else R+L[::-1]
        bm = bmesh.new(); top = [bm.verts.new((p.x, p.y, z+h)) for p in ring]; low = [bm.verts.new((p.x, p.y, z)) for p in ring]; f = bm.faces.new(top); N = len(ring)
        for i in range(N): bm.faces.new((low[i], low[(i+1) % N], top[(i+1) % N], top[i]))
        bm.normal_update(); bmesh.ops.triangulate(bm, faces=[f], ngon_method="EAR_CLIP"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj(bm, m)
    def tag(face, sign):
        w = .62; P = smoothpath(hexa(w)); loft([P.ring(0, 0), P.ring(.003, .06), P.ring(.016, .085), P.ring(.040, .085), P.ring(.050, .060)], gold(1)); loft([P.ring(.046, .045), P.ring(.060, .062), P.ring(.080, .066)], enamel(face), cap=True, smooth=True); sign(); snap(face.replace("k", "tag_", 1), w, w*.866, .08, .06, 3)
    def s_room():          # the sun over wide hills
        cut([(.075*math.cos(a), .055+.075*math.sin(a)) for a in [2*math.pi*i/20 for i in range(20)]], .06, .03, gold(1))
        for a in range(5): t = rad(18+36*a); d = Vector((math.cos(t), math.sin(t))); n = Vector((-d.y, d.x)); c = Vector((0, .055)); q = [c+d*.095-n*.012, c+d*.140-n*.008, c+d*.140+n*.008, c+d*.095+n*.012]; cut([tuple(p) for p in q], .06, .022, gold(1), .003)
        hill = lambda x0, x1, y, h, lo: [(x0, lo)]+[(x1, lo)]+[(x1+(x0-x1)*i/14, y+h*math.sin(math.pi*i/14)) for i in range(15)]
        cut(hill(-.19, .19, -.045, .065, -.13), .06, .040, plain("dff0b8", .6)); cut(hill(-.13, .165, -.115, .055, -.155), .09, .030, IV())
    def s_strong():        # a keep
        t = [(-.075, -.15), (.075, -.15), (.075, .03), (.105, .06), (.105, .15), (.062, .15), (.062, .11), (.024, .11), (.024, .15), (-.024, .15), (-.024, .11), (-.062, .11), (-.062, .15), (-.105, .15), (-.105, .06), (-.075, .03)]
        bm = bmesh.new(); top = [bm.verts.new((x, y, .105)) for x, y in t]; low = [bm.verts.new((x, y, .06)) for x, y in t]; f = bm.faces.new(top)
        for i in range(len(t)): bm.faces.new((low[i], low[(i+1) % len(t)], top[(i+1) % len(t)], top[i]))
        bm.normal_update(); bmesh.ops.triangulate(bm, faces=[f], ngon_method="EAR_CLIP"); obj(bm, IV()); cut([(-.026, -.15), (.026, -.15), (.026, -.075), (0, -.045), (-.026, -.075)], .10, .010, plain("173a78"), .003); cut([(-.013, .0), (.013, .0), (.013, .055), (-.013, .055)], .10, .008, plain("173a78"), .002)
    def s_riches():        # three crystals
        def shard(x, y, w, h, a, c):
            R_ = Matrix.Rotation(a, 2); q = [(0, h), (-w, h*.45), (-w*.8, -h*.5), (w*.8, -h*.5), (w, h*.45)]; q = [R_ @ Vector(p)+Vector((x, y)) for p in q]; m = [R_ @ Vector((0, h*.35))+Vector((x, y)), R_ @ Vector((0, -h*.5))+Vector((x, y))]
            for ids, k in (((0, 1, "a"), 0), ((1, 2, "b", "a"), 1), (("a", "b", 3, 4), 2), ((4, 0, "a"), 3)): bm = bmesh.new(); bm.faces.new([bm.verts.new((*(m[0] if i == "a" else m[1] if i == "b" else q[i]), .115 if i in ("a", "b") else .068)) for i in ids]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); obj(bm, plain(c[k], .35, .3))
        w_ = ("fff2c0", "ffe08a", "f0b040", "ffd060"); shard(-.088, -.045, .045, .105, .42, w_); shard(.090, -.040, .045, .115, -.42, w_); shard(0, .010, .062, .160, 0, ("ffffff", "fff0b8", "f6c050", "ffe08a"))
    def s_wonder(): star(0, 0, .06, .185, .09, .30, gold(1), n=4); star(0, 0, .055, .115, .07, .36, IV(), n=4, turn=math.pi/4)
    def s_fork(): arrow([(0, -.165), (0, -.05), (-.03, .0), (-.085, .055)], .052, .06, .035, IV()); arrow([(0, -.05), (.03, .0), (.085, .055)], .052, .061, .035, IV())
    def s_bend(): arrow([(.05+.115*math.cos(a), -.02+.115*math.sin(a)) for a in [rad(-20-i*16) for i in range(9)]]+[(-.066, .02)], .052, .06, .035, IV())          # a road that turns upward (Three Roads)
    def s_join(): arrow([(-.125, -.150), (-.110, -.095), (-.035, -.035), (0, .015)], .050, .06, .035, IV(), 0); arrow([(.125, -.150), (.110, -.095), (.035, -.035), (0, .015)], .050, .061, .035, IV(), 0); arrow([(0, -.02), (0, .02), (0, .070)], .056, .063, .036, IV())          # two that become one
    for n_, f_ in (("kroom", s_room), ("kstrong", s_strong), ("kriches", s_riches), ("kwonder", s_wonder), ("kfork", s_fork), ("kbend", s_bend), ("kjoin", s_join)): P_[n_.replace("k", "tag_", 1)] = (lambda a, b: lambda: tag(a, b))(n_, f_)
    def m_road():          # a road that winds away, with a point
        pts = [(.115*math.sin(i/22*math.pi*1.75+.35), -.205+.29*i/22) for i in range(23)]; arrow(pts, .088, 0, .06, plain("ffcf8a", .55), 2.3)
    def m_front():         # the enemy's gate: dark stone, red light
        out = [(.17*math.cos(rad(a)), .03+.17*math.sin(rad(a))) for a in range(0, 181, 15)]; q = [(-.17, -.19), (.17, -.19)]+out[1:-1]; cut([(-.17, -.19), (.17, -.19)]+out, 0, .06, plain("9a94a8", .7), .018)
        inn = [(.105*math.cos(rad(a)), .015+.105*math.sin(rad(a))) for a in range(0, 181, 15)]; cut([(-.105, -.19), (.105, -.19)]+inn, .055, .012, plain("ff4a28", .5), .004); cut([(-.060, -.19), (.060, -.19)]+[(x*.57, (y-.015)*.6-.02) for x, y in inn], .065, .010, plain("ffb060", .5), .004)
        for s in (-1, 1): cut([(s*.10-.03, .16), (s*.10+.03, .16), (s*.15, .225)][::1], .02, .04, plain("9a94a8", .7), .006)
    def m_danger():        # a warning
        cut([(.21, 0), (0, .21), (-.21, 0), (0, -.21)], 0, .05, plain("ff6a4a", .5), .020); cut([(.020, -.035), (.030, .115), (-.030, .115), (-.020, -.035)], .05, .014, IV(), .004); cut([(.027*math.cos(a), -.090+.027*math.sin(a)) for a in [2*math.pi*i/12 for i in range(12)]], .05, .014, IV(), .004)
    def m_turn(): arrow([(.135*math.cos(rad(a)), .135*math.sin(rad(a))) for a in range(-60, 201, 13)], .062, 0, .05, plain("ffffff", .6), 2.5)
    def m_mirror():
        for s in (-1, 1): q = [(s*.055, -.13), (s*.20, -.13), (s*.055, .15)]; cut(q if s > 0 else q[::-1], 0, .05, plain("ffffff" if s > 0 else "9fb4e8", .6), .008)
        for y in (-.18, -.09, 0, .09): cut([(-.013, y), (.013, y), (.013, y+.055), (-.013, y+.055)], 0, .04, plain("ffd36a", .6), .002)
    for f_ in (m_road, m_front, m_danger, m_turn, m_mirror): P_[f_.__name__.replace("m_", "mini_", 1)] = (lambda f: lambda: (f(), snap(f.__name__.replace("m_", "mini_", 1), .46, .46, .06, .03, 4)))(f_)
'''
try: import bpy; INSIDE = True
except ImportError: INSIDE = False
if INSIDE:
    src = open(os.path.join(HERE, "ui.py"), encoding="utf8").read(); at = "    for n, f in P_.items():"; assert src.count(at) == 1
    exec(compile(src.replace(at, PIECES+at), os.path.join(HERE, "ui.py"), "exec"), dict(__file__=os.path.join(HERE, "ui.py"), __name__="ui_land"))
elif __name__ == "__main__" and "--faces" in sys.argv:          # the pictures of tools/choose.sh faces, cut out, with the thin dark line and small shadow of the game's other cards
    from PIL import Image, ImageFilter, ImageChops
    import numpy as np
    def cut_out(f):          # the same picture before black and before white: what differs is see-through
        b, w = (np.asarray(Image.open(os.path.join(HERE, "..", "out", p+f)).convert("RGB")).astype(np.float32) for p in ("face_", "faceW_")); a = np.clip(1-(w-b).mean(2)/max((w-b)[0, 0].mean(), 1), 0, 1); return Image.fromarray(np.dstack([np.clip(b/np.maximum(a, .02)[..., None], 0, 255), a*255]).astype("uint8"), "RGBA")
    ui = __import__("ui"); W, H = 264, 184; n = 0
    for f in sorted(os.listdir(os.path.join(HERE, "..", "out"))):
        if not (f.startswith("face_") and f.endswith(".png")): continue
        i = cut_out(f[5:]); a = i.getchannel("A"); i = i.crop(a.point(lambda v: 255 if v > 40 else 0).getbbox()); k = min((W-16)/i.width, (H-16)/i.height); i = i.resize((round(i.width*k), round(i.height*k)), Image.LANCZOS)
        o = Image.new("RGBA", (W, H), 0); o.paste(i, ((W-i.width)//2, H-10-i.height)); a = o.getchannel("A"); s = Image.new("L", o.size, 0); s.paste(a, (0, 4)); s = s.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v*.7)); l = a.filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: min(255, int(v*2.0))); s = ImageChops.lighter(s, l.point(lambda v: int(v*.8)))
        b = Image.new("RGBA", o.size, (7, 10, 28, 0)); b.putalpha(s); b.alpha_composite(o); name = "land_"+f[5:-4]; b.save(os.path.join(ui.DST, name+".png"), optimize=True); n += 1
        if not os.path.exists(os.path.join(ui.DST, name+".png.import")): open(os.path.join(ui.DST, name+".png.import"), "w", newline="\n").write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\ncompress/mode=0\nmipmaps/generate=true\nprocess/fix_alpha_border=true\ndetect_3d/compress_to=0\n')
    print(n, "faces")
elif __name__ == "__main__":
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(HERE, "build.py"), "ui_land.py"]+[a for a in sys.argv if a.startswith("--")])
    if r.returncode: sys.exit(r.returncode)
    __import__("ui").bake()
