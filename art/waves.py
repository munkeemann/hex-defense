"""python art/build.py waves.py [--only=wave_crest]   -> game/assets/water/wave_*.glb
Low glassy swells bent like a bow, their ends swept back and thinning to nothing, with a thin line of foam along the lip (a thick cap makes them look like fish). +Y is the way they travel. The shader (game/shaders/wave.gdshader) makes them swell, curl and sink, so the meshes carry more than a shape:
Col r = foam, g = how thin the water is there (light shines through), b = a number of its own for every bead; UV = way back to the smooth swell (forward, up); UV2 = foam thickness (it grows along the normal), 1 for loose beads."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
CURL = [(-.64,-.07), (-.42,.035), (-.24,.135), (-.08,.250), (.07,.325), (.19,.325), (.275,.275), (.265,.215), (.175,.195), (.115,.130), (.125,.045), (.25,-.07)]
SWELL = [(-.64,-.07), (-.45,.020), (-.30,.095), (-.17,.160), (-.06,.200), (.03,.208), (.09,.192), (.13,.165), (.165,.130), (.20,.085), (.245,.025), (.33,-.07)]
THIN = [0, .05, .20, .45, .80, 1, 1, .9, .75, .50, .22, 0]
class Part:
    def __init__(s): s.V = []; s.F = []; s.D = []
    def v(s, p, foam, thin, own, way=(0, 0), r=0, bead=0): s.V.append(Vector(p)); s.D.append(((foam, thin, own, 1), way, (r, bead))); return len(s.V)-1
def wave(name, L=1.0, bend=.10, tall=.80, thick=.150, top=.10, seed=1, flip=False, n=18, drops=2):
    """u runs from one thin end (-1) to the other (1); the crest is highest at top."""
    R = random.Random(seed); m = Part()
    base = lambda u: Vector((u*L, bend*(1-u*u)-bend*.5)); head = lambda u: (base(u+.01)-base(u-.01)).normalized()
    full = lambda u: max(0, 1-(abs((u-top)/(1+top)) if u < top else abs((u-top)/(1-top)))**2.2); H = lambda u: tall*full(u)
    def put(u, y, z): d = head(u); b = base(u); return (b.x-d.y*y, b.y+d.x*y, z)
    prof = lambda P, q, u: (P[q][0]*(.40+.60*full(u)), P[q][1]*max(H(u), .02) if P[q][1] > 0 else P[q][1])
    rows = []; US = [-math.cos(math.pi*i/n) for i in range(n+1)]
    for u in US:
        row = []
        for q in range(len(CURL)): a, b = prof(CURL, q, u), prof(SWELL, q, u); row.append(m.v(put(u, *a), 0, THIN[q]*full(u), 0, (b[0]-a[0], b[1]-a[1])))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for q in range(len(CURL)-1): m.F.append((a[q], b[q], b[q+1], a[q+1]))
    g = 9; tube_ = []          # the foam: a loaf that lies on the lip and hangs a little over it, lumpy along the front
    for i, u in enumerate(US):
        a, c = prof(CURL, 5, u), prof(SWELL, 5, u); r = .004+thick*full(u)**.80*(1+.20*math.sin(u*8+seed*2)+.13*math.sin(u*17+seed)); d = head(u); s_ = Vector((-d.y, d.x, 0)); o = Vector(put(u, a[0]-.02, a[1]-r*.25))
        tube_.append([m.v(o+s_*math.cos(2*math.pi*k/g)*r*1.05+Vector((0, 0, math.sin(2*math.pi*k/g)*r*.95)), 1, .5+.5*math.sin(2*math.pi*k/g), 0, (c[0]-a[0], c[1]-a[1]), r) for k in range(g)])
    for a, b in zip(tube_, tube_[1:]):
        for k in range(g): m.F.append((a[k], b[k], b[(k+1) % g], a[(k+1) % g]))
    for i in range(drops):          # loose drops thrown ahead
        q = base(R.uniform(-.5, .6))+Vector((0, R.uniform(.34, .60))); r = R.uniform(.022, .042); o = len(m.V); own = R.random(); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
        for v in bm.verts: m.v((q.x+v.co.x*r, q.y+v.co.y*r, .06+v.co.z*r), 1, .5+.5*v.co.z, own, (0, 0), r, 1)
        m.F += [tuple(o+v.index for v in f.verts) for f in bm.faces]; bm.free()
    if flip: m.V = [Vector((-v.x, v.y, v.z)) for v in m.V]
    me = bpy.data.meshes.new(name); me.from_pydata(m.V, [], m.F); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update(); sheet = [f for f in bm.faces if all(v.index < len(rows)*len(CURL) for v in f.verts)]
    if sum(f.normal.z*f.calc_area() for f in sheet) < 0: bmesh.ops.reverse_faces(bm, faces=sheet)
    bm.to_mesh(me); bm.free()
    c = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); a = me.uv_layers.new(name="UVMap"); b = me.uv_layers.new(name="UV2")
    for l in me.loops: d = m.D[l.vertex_index]; c.data[l.index].color = d[0]; a.data[l.index].uv = (d[1][0], 1-d[1][1]); b.data[l.index].uv = (d[2][0], 1-d[2][1])
    me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); me.materials.append(mat("vc")); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); export("water", name)
def wave_crest(): wave("wave_crest", L=.95, bend=.30, tall=.70, thick=.070, seed=1)
def wave_roll(): wave("wave_roll", L=.75, bend=.24, tall=.72, thick=.075, top=-.25, seed=5, drops=1)
def wave_long(): wave("wave_long", L=1.25, bend=.36, tall=.72, thick=.070, top=.25, seed=3, n=24)
def wave_low(): wave("wave_low", L=.95, bend=.20, tall=.46, thick=.045, top=0, seed=7, drops=0)
ALL = dict(wave_crest=wave_crest, wave_long=wave_long, wave_roll=wave_roll, wave_low=wave_low)
only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), None)
for k, f in ALL.items():
    if not only or k in only: reset(); f()
