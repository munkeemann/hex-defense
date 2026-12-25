"""Just enough of bmesh for art/kit.py."""
import types, math
from mathutils import Vector
class VT:
    def __init__(s,co): s.co=Vector(co)
class FC:
    def __init__(s,v): s.verts=list(v); s.normal=Vector((0,0,0)); s.smooth=True
    def calc_center_median(s): return sum((v.co for v in s.verts),Vector())/len(s.verts)
class L(list):
    def __init__(s,k): s.k=k
    def new(s,a): o=s.k(a); s.append(o); return o
class BM:
    def __init__(s): s.verts=L(VT); s.faces=L(FC); s.edges=[]
    def normal_update(s):
        for f in s.faces:
            n=Vector(); q=[v.co for v in f.verts]
            for a,b in zip(q,q[1:]+q[:1]): n=n+a.cross(b)
            f.normal=n.normalized()
    def free(s): pass
def new(): return BM()
def create_cube(bm,size=1):
    h=size/2; v=[bm.verts.new((x*h,y*h,z*h)) for x in (-1,1) for y in (-1,1) for z in (-1,1)]
    for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)): bm.faces.new([v[i] for i in f])
def create_icosphere(bm,subdivisions=1,radius=1):
    t=(1+5**.5)/2; P=[Vector(p).normalized() for p in ((-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1))]; F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(subdivisions-1):
        G=[]
        for a,b,c in F: k=len(P); P+=[((P[x]+P[y])/2).normalized() for x,y in ((a,b),(b,c),(c,a))]; G+=[(a,k,k+2),(b,k+1,k),(c,k+2,k+1),(k,k+1,k+2)]
        F=G
    v=[bm.verts.new(p*radius) for p in P]; [bm.faces.new([v[i] for i in f]) for f in F]
def recalc_face_normals(bm,faces=()):
    if not bm.verts: return
    c=sum((v.co for v in bm.verts),Vector())/len(bm.verts); bm.normal_update()
    for f in bm.faces:
        if f.normal.dot(f.calc_center_median()-c)<0: f.verts.reverse()
ops=types.SimpleNamespace(create_cube=create_cube,create_icosphere=create_icosphere,recalc_face_normals=recalc_face_normals,bevel=lambda *a,**k:None,delete=lambda *a,**k:None)
