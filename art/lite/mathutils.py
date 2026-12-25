import math, sys, types
import numpy as np
class Vector:
    __slots__=("a",)
    def __init__(s, v=(0,0,0)): s.a=np.array([float(x) for x in v])
    def __iter__(s): return iter(s.a.tolist())
    def __len__(s): return len(s.a)
    def __getitem__(s,i): r=s.a[i]; return float(r) if np.ndim(r)==0 else r
    def __setitem__(s,i,v): s.a[i]=v
    x=property(lambda s: float(s.a[0]), lambda s,v: s.a.__setitem__(0,v)); y=property(lambda s: float(s.a[1]), lambda s,v: s.a.__setitem__(1,v)); z=property(lambda s: float(s.a[2]), lambda s,v: s.a.__setitem__(2,v)); xy=property(lambda s: Vector(s.a[:2]))
    def __add__(s,o): assert isinstance(o,Vector),type(o); return W(s.a+o.a)
    def __sub__(s,o): assert isinstance(o,Vector),type(o); return W(s.a-o.a)
    def __mul__(s,k): assert not isinstance(k,(tuple,list)); return W(s.a*k.a) if isinstance(k,Vector) else W(s.a*float(k))
    __rmul__=__mul__
    def __truediv__(s,k): return W(s.a/k)
    def __neg__(s): return W(-s.a)
    def __iadd__(s,o): return s+o
    def __imul__(s,k): return s*k
    def copy(s): return W(s.a.copy())
    def cross(s,o): return W(np.cross(s.a,o.a))
    def dot(s,o): return float(s.a@o.a)
    def lerp(s,o,t): return W(s.a+(o.a-s.a)*float(t))
    length=property(lambda s: float(np.linalg.norm(s.a)))
    def normalized(s): l=s.length; return W(s.a/l) if l>1e-9 else W(s.a*0)
    def normalize(s): s.a=s.normalized().a
    def rotation_difference(s,o):
        a,b=s.normalized(),o.normalized(); c=a.cross(b); d=a.dot(b)
        if c.length<1e-8: return Quat(np.eye(3) if d>0 else Matrix.Rotation(math.pi,3,V_perp(a)).m)
        return Quat(Matrix.Rotation(math.atan2(c.length,d),3,c).m)
    def to_4x4(s): raise TypeError
def V_perp(a): b=a.cross(Vector((1,0,0))); return b if b.length>.1 else a.cross(Vector((0,1,0)))
def W(a): v=Vector.__new__(Vector); v.a=np.asarray(a,float); return v
class Matrix:
    def __init__(s,m=None): s.m=np.eye(4) if m is None else np.array([list(r) for r in m],float)
    @staticmethod
    def Identity(n): return Matrix(np.eye(n))
    @staticmethod
    def Translation(v): m=np.eye(4); m[:3,3]=list(v); return Matrix(m)
    @staticmethod
    def Diagonal(v): return Matrix(np.diag(list(v)))
    @staticmethod
    def Rotation(a,n,ax):
        ax=dict(X=(1,0,0),Y=(0,1,0),Z=(0,0,1)).get(ax,ax) if isinstance(ax,str) else ax; k=np.array(list(ax),float); k/=np.linalg.norm(k); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); r=np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K; m=np.eye(n); m[:3,:3]=r; return Matrix(m)
    def __matmul__(s,o):
        if isinstance(o,Vector): return W(s.m@o.a) if len(s.m)==3 else W((s.m@np.append(o.a,1))[:3])
        if isinstance(o,Matrix): return Matrix(s.m@o.m)
        raise TypeError(type(o))
    def transposed(s): return Matrix(s.m.T)
    def inverted(s): return Matrix(np.linalg.inv(s.m))
    def to_4x4(s): m=np.eye(4); n=len(s.m); m[:n,:n]=s.m; return Matrix(m)
    def to_3x3(s): return Matrix(s.m[:3,:3])
    def to_matrix(s): return s
    def to_euler(s,order="XYZ",prev=None):
        m=s.m; y=math.asin(max(-1,min(1,-m[2,0]))); x=math.atan2(m[2,1],m[2,2]); z=math.atan2(m[1,0],m[0,0])
        if prev is not None:
            f=lambda e: [a+2*math.pi*round((p-a)/(2*math.pi)) for a,p in zip(e,prev)]; A=f((x,y,z)); B=f((x+math.pi,math.pi-y,z+math.pi)); d=lambda e: sum(abs(a-p) for a,p in zip(e,prev)); x,y,z=min((A,B),key=d)
        return Euler((x,y,z))
class Quat(Matrix): pass
class Euler(list):
    def __init__(s,v=(0,0,0),order="XYZ"): list.__init__(s,[float(a) for a in v]); assert len(s)==3
    def to_matrix(s): return Matrix.Rotation(s[2],3,"Z")@Matrix.Rotation(s[1],3,"Y")@Matrix.Rotation(s[0],3,"X")
noise=types.SimpleNamespace(noise=lambda v: math.sin(v.x*3.1+v.y*5.7)*math.cos(v.z*4.3)*.5)
class BVHTree:
    @classmethod
    def FromPolygons(c,P,F):
        s=c(); T=[(P[f[0]].a,P[f[i]].a,P[f[i+1]].a) for f in F for i in range(1,len(f)-1)]; s.T=np.array(T) if T else np.zeros((0,3,3)); return s
    def ray_cast(s,o,d,far=1e9):
        if not len(s.T): return (None,None,None,None)
        A,e1,e2=s.T[:,0],s.T[:,1]-s.T[:,0],s.T[:,2]-s.T[:,0]; h=np.cross(d.a[None],e2); a=(e1*h).sum(1); f=np.where(abs(a)>1e-9,1/np.where(a==0,1,a),0); q=o.a-A; u=f*(q*h).sum(1); w=np.cross(q,e1); v=f*(w@d.a); t=f*(e2*w).sum(1); ok=(abs(a)>1e-9)&(u>=0)&(v>=0)&(u+v<=1)&(t>1e-5)&(t<far)
        if not ok.any(): return (None,None,None,None)
        i=np.argmin(np.where(ok,t,1e9)); return (W(o.a+d.a*t[i]),Vector((0,0,1)),int(i),float(t[i]))
bv=types.ModuleType("mathutils.bvhtree"); bv.BVHTree=BVHTree; sys.modules["mathutils.bvhtree"]=bv
