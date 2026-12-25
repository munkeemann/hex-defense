"""What the three big bads of night 50 share (art/hollow_king.py, art/ash_wyrm.py, art/night_mother.py): a rig with more parts than a creature of every night has, legs that stand anywhere round the body, and pictures.
  python art/build.py hollow_king.py [--film=walk,shake] [--look] [--fast]      pictures go to art/shots/<name>_look.png and <name>_film.png
Same rules as units.py: +Y is the front, the creature's right hand is +X. Every one of them has the clips walk, idle, attack (the blow lands at 0.4 s), shake (a phase ends), enter and death (long: scripts/boss/fall.gd plays it)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units2 import *
import units
PI = math.pi
V = lambda *a: Vector(a)
def arg(n, d=None): return next((a.split("=", 1)[1] if "=" in a else "1" for a in ARGS if a.split("=")[0] == "--"+n), d)
def Rn(a, n): return Matrix.Rotation(a, 3, n)
class Beast(Rig):
    """legs in stars: names whose foot and hip do not lie in one plane along Y bend outwards from the body, as a spider's do. tip[k] = where the foot of leg k rests."""
    most = 48
    def __init__(s, S, parts, tips={}, star=(), knee={}, **k):
        super().__init__(S, parts, legs=tuple(tips), knee=knee or {q: -1 for q in tips}, **k); s.star = set(star)
        for q, p in tips.items(): s.piv["ank"+q] = Vector(p)
    def leg(s, P, k, dx, dy, dz, pitch=0, yaw=0):
        if k not in s.star: return super().leg(P, k, dx, dy, dz, pitch, yaw)
        T, H = "Thigh"+k, "Shin"+k; tgt = s.piv["ank"+k]+Vector((dx, dy, dz)); par = s.par[T]; M = s.m(P, par) if par else Matrix(); d = M.inverted() @ tgt-s.rest[T]
        kv, av = s.piv[H]-s.piv[T], s.piv["ank"+k]-s.piv[H]; w = s.piv["ank"+k]-s.piv[T]; f0 = math.atan2(w.y, w.x); f1 = math.atan2(d.y, d.x); e = Vector((math.cos(f0), math.sin(f0), 0)); n = Vector((e.y, -e.x, 0))
        a, b = (kv.dot(e), kv.z), (av.dot(e), av.z); t = (math.hypot(d.x, d.y), d.z); la, lb = math.hypot(*a), math.hypot(*b); L = max(abs(la-lb)*1.02, min(math.hypot(*t), (la+lb)*.998))
        g = -math.acos(max(-1, min(1, (L*L-la*la-lb*lb)/(2*la*lb)))); ka = (g-(ang(b)-ang(a))+PI) % (2*PI)-PI; c, q = math.cos(ka), math.sin(ka); al = (ang(t)-ang((a[0]+b[0]*c-b[1]*q, a[1]+b[0]*q+b[1]*c))+PI) % (2*PI)-PI
        P[T] = {"rot": [D_(x) for x in eul(Matrix.Rotation(f1-f0, 3, "Z") @ Rn(al, n))]}; P[H] = {"rot": [D_(x) for x in eul(Rn(ka, n))]}
def crease(o, deep=.0, seed=0, grain=6.0):
    """hide and old iron are never smooth"""
    for v in o.data.vertices: v.co += v.normal*(noise.noise(v.co*grain+Vector((seed, 0, 0)))*deep)
    return o
def paint(o, f):
    """f(place, normal, colour) -> colour for every corner of every face: soft patches, singed edges"""
    la = o.data.color_attributes["Col"].data; me = o.data
    for p in me.polygons:
        for i in p.loop_indices: c = la[i].color; la[i].color = (*f(me.vertices[me.loops[i].vertex_index].co, p.normal, tuple(c[:3]))[:3], 1)
    return o
def dull(): 
    for m in bpy.data.materials:
        if m.name.startswith("glow_"): next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .85
def done(name, H, clips, W=None, look=None, front=("walk", 0)):
    """shade, export, pictures. clips: [(name, seconds)]"""
    bpy.context.view_layer.update(); zs = [o.matrix_world @ v.co for o in bpy.context.scene.objects if o.type == "MESH" for v in o.data.vertices]
    print("NOTE %s height=%.2f width=%.2f length=%.2f (%.2f to %.2f) objects=%d" % (name, max(v.z for v in zs), max(v.x for v in zs)-min(v.x for v in zs), max(v.y for v in zs)-min(v.y for v in zs), min(v.y for v in zs), max(v.y for v in zs), sum(o.type == "MESH" for o in bpy.context.scene.objects)))
    print("NOTE   " + " ".join("%s=%d" % (o.name, sum(len(p.vertices)-2 for p in o.data.polygons)) for o in bpy.context.scene.objects if o.type == "MESH"))
    if not arg("fast"): shade_all(ao=.5, reach=.35*H, angle=44, ground=True); export("units", name)
    if arg("film"):
        for c, T in clips:
            if c in arg("film").split(","): sheet_render(name+"_film_"+c, [(c, T*i/(8 if c in ("walk", "idle", "crawl", "fly") else 7), yaw, pit, 1) for yaw, pit in ((90, 4), (215, 38)) for i in range(8)], 8, H, W, 210)
    if arg("look"):
        dull(); c, t = front; sheet_render(name+"_look", look or [(c, t, 205, 12, 1), (c, t, 180, 4, 1), (c, t, 90, 6, 1), (c, t, 215, 52, 1), (c, t, 330, 52, 1), (c, t, 0, 52, 1)], 3, H, W, 400, False)
    pose(None)
