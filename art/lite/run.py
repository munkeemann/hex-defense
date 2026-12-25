"""A plain look at a build script without Blender: runs it on small copies of bpy, bmesh and mathutils (this folder).
It is a heavy command like the others: ALWAYS through tools/quiet.py, one at a time.
    python tools/quiet.py 90 python art/lite/run.py <function of art/sw6.py> [views] [--span=9 --at=x,y,z --yaw=0 --pitch=52]     pictures in out/lite: 1 2 3 = levels, f.62 = a moment of fire, <clip>:<t>
    python tools/quiet.py 90 python art/lite/run.py <function>_trim A1A2A3 B1B2B3                                                 the same with its upgrade parts
    ... --glb                                                                                                                    also writes a provisional model (no Blender shading)
The final models come from Blender: art/build.py on the same script."""
import sys, os, math, types, ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(os.path.dirname(H)); sys.path[:0]=[H,os.path.join(R,"art")]
import numpy as np, bpy, bmesh
from mathutils import *
from PIL import Image
GLB="--glb" in sys.argv; name=sys.argv[1]; views=[a for a in sys.argv[2:] if not a.startswith("--")]; opt={a[2:].split("=")[0]:a.split("=")[1] for a in sys.argv if a.startswith("--") and "=" in a}; sys.argv=[sys.argv[0]]
OB=bpy.ALL; trim=name.endswith("_trim")
class Objs:
    def __iter__(s): return iter(list(OB))
    def remove(s,o): OB.remove(o)
    def get(s,n): return next((o for o in OB if o.name==n),None)
    def new(s,n,d): o=bpy.Obj(n,d); return o
bpy.data=types.SimpleNamespace(objects=Objs(),materials=types.SimpleNamespace(get=lambda n:None))
scene=types.SimpleNamespace(objects=Objs(),collection=types.SimpleNamespace(objects=types.SimpleNamespace(link=lambda o: OB.append(o)))); bpy.context=types.SimpleNamespace(scene=scene,view_layer=types.SimpleNamespace(update=lambda:None)); bpy.types=types.SimpleNamespace()
import kit
def chamfer(bm,d):
    """A box with every edge cut once."""
    out=bmesh.new(); C=sum((v.co for v in bm.verts),Vector())/8; pt={}
    m=min((a.co-b.co).length for f in bm.faces for a,b in zip(f.verts,f.verts[1:]+f.verts[:1])); d=min(d,.32*m)
    for i,f in enumerate(bm.faces):
        for a,v,b in zip(f.verts[-1:]+f.verts[:-1],f.verts,f.verts[1:]+f.verts[:1]): pt[i,id(v)]=out.verts.new(v.co+(a.co-v.co).normalized()*d+(b.co-v.co).normalized()*d)
        out.faces.new([pt[i,id(v)] for v in f.verts])
    E={}
    for i,f in enumerate(bm.faces):
        for a,b in zip(f.verts,f.verts[1:]+f.verts[:1]): E.setdefault(frozenset((id(a),id(b))),[]).append((i,id(a),id(b)))
    for (i,a,b),(j,_,_) in E.values(): out.faces.new([pt[i,b],pt[i,a],pt[j,a],pt[j,b]])
    for v in bm.verts: out.faces.new([pt[i,id(v)] for i,f in enumerate(bm.faces) if v in f.verts])
    bmesh.recalc_face_normals(out); return out
def new_obj(name,bm,color="stone",kind="vc",bevel=0,seg=2,smooth=True):
    bmesh.recalc_face_normals(bm)
    if bevel>0 and len(bm.verts)==8 and len(bm.faces)==6: bm=chamfer(bm,bevel)
    bm.normal_update(); me=bpy.Mesh(name); ix={id(v):i for i,v in enumerate(bm.verts)}; C=[]
    for f in bm.faces: c=color(f.calc_center_median(),f.normal) if callable(color) else kit.col(color); assert not isinstance(c,str),("colour is a word",name,c); C.append([(*c[:3],1)]*len(f.verts))
    me.add([v.co.copy() for v in bm.verts],[[ix[id(v)] for v in f.verts] for f in bm.faces],C); me.materials=[bpy.Mat_(kind)]; o=bpy.Obj(name,me); OB.append(o); return o
kit.new_obj=new_obj; kit.reset=lambda: OB.clear()
def join(objs,name):
    objs=[o for o in objs if o]; a=objs[0]; me=bpy.Mesh(name)
    for o in objs:
        assert o in OB,("used twice",name,o.name); b=len(me.materials); me.materials+=o.data.materials; me.add([o.matrix_world@v.co for v in o.data.vertices] if o.location.length>0 else [v.co for v in o.data.vertices],[p.vertices for p in o.data.polygons],[[o.data.cols[i].color for i in p.loop_indices] for p in o.data.polygons],[p.material_index+b for p in o.data.polygons]); [setattr(q,'sp',p.sp) for p,q in zip(o.data.polygons,me.polygons[-len(o.data.polygons):])] if o.data.polygons else None; OB.remove(o)
    n=bpy.Obj(name,me); OB.append(n); return n
kit.join=join; CL={}
def clip(name,length,keys,loop=False):
    CL[name]=length
    for o,ch in keys.items():
        assert o in OB,("clip on a lost object",name,o.name); o.anim[name]=ch
        for k,q in ch.items():
            T=[t for t,_ in q]; assert T==sorted(T) and len(set(T))==len(T),("times",name,o.name,k)
            if T[-1]>length+.05: print("too long",name,o.name,k,T[-1],length)
kit.clip=clip
def pose(name=None,t=0):
    for o in OB:
        for k in ("location","rotation_euler","scale"):
            if "r_"+k not in o.p: o.p["r_"+k]=getattr(o,k)
        o.location=o.p["r_location"]; o.rotation_euler=Euler(); o.scale=Vector((1,1,1)); ch=o.anim.get(name,{})
        for k,q in ch.items():
            v=q[0][1]
            for (a,x),(b,y) in zip(q,q[1:]):
                if t>=a: f=min(1,(t-a)/(b-a)); X,Y=[np.array(list(z) if hasattr(z,"__iter__") else [z]*3,float) for z in (x,y)]; v=X+(Y-X)*f
            v=np.array(list(v) if hasattr(v,"__iter__") else [v]*3,float)
            if k=="rot": o.rotation_euler=Euler(np.radians(v))
            elif k=="loc": o.location=o.p["r_location"]+Vector(v)
            else: o.scale=Vector(v)
kit.pose=pose; kit.export=lambda f,n: (print("OK",f,n,kit.tris()), glb(f,n) if GLB and not trim else None); kit.shade_all=lambda **k: None
import craft
def mb_obj(s,kind="vc",name="mb"):
    if not s.f: return None
    me=bpy.Mesh(name); me.add([Vector(p) for p in s.v],s.f,[[(*q[:3],1) for q in c] for c in s.c]); me.materials=[bpy.Mat_(kind)]; o=bpy.Obj(name,me); OB.append(o); return o
craft.MB.obj=mb_obj; 
def spare(o):
    if o:
        for p in o.data.polygons: p.sp=1
    return o
def strip_down(o,z=-.75): o.data.polygons=[p for p in o.data.polygons if p.normal.z>=z]; return o
craft.spare=spare; craft.strip_down=strip_down; craft.shade_scene=lambda **k:None; craft.pose=pose; craft.clip=clip
import footing; footing.shade_big=lambda **k:None
import sw6
sw6.shade_big=lambda **k:None; sw6.clip=clip
def ears(P):
    """Triangles of a flat polygon, also one with inward corners."""
    n=len(P)
    if n==3: return [(0,1,2)]
    N=sum((np.cross(P[i],P[(i+1)%n]) for i in range(n)),np.zeros(3)); k=int(np.argmax(abs(N))); a,b=[(1,2),(2,0),(0,1)][k]; q=[(p[a],p[b]) for p in P]; sg=1 if N[k]>0 else -1; cr=lambda i,j,l: sg*((q[j][0]-q[i][0])*(q[l][1]-q[i][1])-(q[j][1]-q[i][1])*(q[l][0]-q[i][0])); L=list(range(n)); T=[]
    while len(L)>3:
        for m in range(len(L)):
            i,j,l=L[m-1],L[m],L[(m+1)%len(L)]
            if cr(i,j,l)>1e-12 and not any(cr(i,j,o)>1e-12 and cr(j,l,o)>1e-12 and cr(l,i,o)>1e-12 for o in L if o not in (i,j,l)): break
        else: m=0; i,j,l=L[-1],L[0],L[1]
        T.append((i,j,l)); L.pop(m)
    return T+[tuple(L)]
def contact(M,reach=.6,ao=.46,keep=.72,n=14):
    """The soft shade where things meet, as kit.shade_all bakes it: M = [(world points of a corner, world normal, colours)] lists per mesh."""
    R=np.random.default_rng(1); D=R.normal(size=(n,3)); D/=np.linalg.norm(D,axis=1)[:,None]; D=D.astype("f4"); TR=np.concatenate([m["tri"] for m in M]+[np.array([[(-20,-20,-.001),(20,-20,-.001),(0,30,-.001)]])]).astype("f4"); lo,hi=TR.min(1),TR.max(1)
    P=np.concatenate([m["p"] for m in M]).astype("f4"); N=np.concatenate([m["n"] for m in M]).astype("f4"); key=np.round(np.concatenate([P*500,N*8],1)).astype("i4"); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); P,N=P[ix]+N[ix]*.010,N[ix]; A=np.zeros(len(P),"f4"); cell=np.floor(P/reach).astype("i4"); _,g=np.unique(cell,axis=0,return_inverse=True); g=g.reshape(-1)
    for c in range(g.max()+1):
        I=np.where(g==c)[0]; a,b=P[I].min(0)-reach,P[I].max(0)+reach; T=TR[((hi>=a)&(lo<=b)).all(1)]
        if not len(T): continue
        e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]
        for d in D:
            for s in (1,-1):
                J=I[(N[I]@d)*s>0]
                if not len(J): continue
                dd=d*s; h=np.cross(dd[None],e2); det=(e1*h).sum(1); f=np.where(abs(det)>1e-9,1/np.where(det==0,1,det),0); q=P[J][:,None]-T[None,:,0]; u=(q*h).sum(2)*f; w=np.cross(q,e1[None]); v=(w@dd)*f; t=(w*e2[None]).sum(2)*f; t=np.where((u>=0)&(v>=0)&(u+v<=1)&(t>1e-4)&(t<reach)&(abs(det)>1e-9),t,reach).min(1); A[J]+=(N[J]@dd)*(1-t/reach)
    W=abs(N@D.T).sum(1); a=1-ao*np.minimum(1,1.5*A/np.maximum(W,1e-6)); a=a[inv]; k=0
    for m in M:
        l=len(m["p"]); b=a[k:k+l]; k+=l; warm=1-b; C=m["c"]; S=np.stack([C[:,0]*(b+.05*warm),C[:,1]*b,C[:,2]*(b+.10*warm)],1); sp=m["sp"][:,None]*keep; m["c"]=np.where(m["glow"][:,None],C,S+(C-S)*sp)
def glb(folder,name):
    import json,struct
    pose(None); B=bytearray(); V=[]; AC=[]; kinds=[]; J=dict(asset=dict(version="2.0",generator="art/lite"),extensionsUsed=["KHR_materials_emissive_strength"],scene=0,nodes=[],meshes=[],materials=[],animations=[])
    def acc(a,ct,ty,norm=False,mm=False,target=None):
        a=np.ascontiguousarray(a); B.extend(b"\0"*(-len(B)%4)); V.append(dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes,**({"target":target} if target else {}))); B.extend(a.tobytes()); d=dict(bufferView=len(V)-1,componentType=ct,count=len(a),type=ty)
        if norm: d["normalized"]=True
        if mm: q=a.reshape(len(a),-1); d["min"]=[float(x) for x in q.min(0)]; d["max"]=[float(x) for x in q.max(0)]
        AC.append(d); return len(AC)-1
    def mat_(k):
        if k not in kinds:
            kinds.append(k); m=dict(name=k,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=.75 if k=="metal" else 0,roughnessFactor=.38 if k=="metal" else .85))
            if k.startswith("glow_"): c=list(kit.lin(kit.GLOW[k[5:]][0])); m["emissiveFactor"]=c; m["extensions"]=dict(KHR_materials_emissive_strength=dict(emissiveStrength=kit.GLOW[k[5:]][1])); m["pbrMetallicRoughness"]=dict(baseColorFactor=c+[1],metallicFactor=0,roughnessFactor=.5)
            J["materials"].append(m)
        return kinds.index(k)
    up=lambda a: np.stack([a[:,0],a[:,2],-a[:,1]],1); L=list(OB); M=[]
    for o in L:
        if not o.data or not o.data.polygons: continue
        X=np.array([list(v.co) for v in o.data.vertices]); w=o.matrix_world.m; F=o.data.polygons; FN=[np.array(list(p.normal)) for p in F]; at={}
        for i,p in enumerate(F):
            for v in p.vertices: at.setdefault(v,[]).append(i)
        ps,ns,cs,gs,ks,sp,tr=[],[],[],[],[],[],[]; lim=math.cos(math.radians(38))
        for i,p in enumerate(F):
            Q=[X[v] for v in p.vertices]; cn=[]
            for v in p.vertices: s=sum((FN[j] for j in at[v] if FN[j]@FN[i]>lim),np.zeros(3)); l=np.linalg.norm(s); cn.append(s/l if l>1e-9 else FN[i])
            kd=o.data.materials[p.material_index].name; cl=[o.data.cols[l].color[:3] for l in p.loop_indices]
            for t in ears(Q): ps+=[Q[a] for a in t]; ns+=[cn[a] for a in t]; cs+=[cl[a] for a in t]; ks+=[kd]*3; sp+=[p.sp]*3
        ps,ns,cs=np.array(ps),np.array(ns),np.array(cs,float); W_=ps@w[:3,:3].T+w[:3,3]; M.append(dict(o=o,x=ps,p=W_,n=ns,c=cs,sp=np.array(sp,float),glow=np.array([k.startswith("glow") for k in ks]),k=np.array(ks),tri=W_.reshape(-1,3,3)))
    contact(M); only=getattr(glb,'only',None)
    if only: L=[o for o in L if id(o) in only]; M=[m for m in M if id(m['o']) in only]
    idx={id(o):i for i,o in enumerate(L)}
    for o in L: n=dict(name=o.name,translation=[o.location.x,o.location.z,-o.location.y]); ch=[idx[id(c)] for c in L if c.parent is o]; n.update(children=ch) if ch else None; J["nodes"].append(n)
    for m in M:
        pr=[]
        for k in sorted(set(m["k"])):
            s=m["k"]==k; a=np.concatenate([up(m["x"][s]),up(m["n"][s])],1).astype("f4"); c=(np.clip(np.concatenate([m["c"][s],np.ones((s.sum(),1))],1),0,1)*65535+.5).astype("u2"); q=np.concatenate([np.round(a*20000).astype("i4"),(c//64).astype("i4")],1); _,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); a,c=a[ix],c[ix]
            pr.append(dict(attributes=dict(POSITION=acc(a[:,:3],5126,"VEC3",mm=True,target=34962),NORMAL=acc(a[:,3:]/np.maximum(1e-9,np.linalg.norm(a[:,3:],axis=1))[:,None].astype("f4"),5126,"VEC3",target=34962),COLOR_0=acc(c,5123,"VEC4",True,target=34962)),indices=acc(inv.reshape(-1).astype("u4"),5125,"SCALAR",target=34963),material=mat_(k)))
        J["meshes"].append(dict(name=m["o"].name,primitives=pr)); J["nodes"][idx[id(m["o"])]]["mesh"]=len(J["meshes"])-1
    J["scenes"]=[dict(name="Scene",nodes=[i for i,o in enumerate(L) if not o.parent])]
    for cn,T in CL.items():
        F=round(T*kit.FPS); an=dict(name=cn,channels=[],samplers=[]); ti=acc((np.arange(F+1)/kit.FPS).astype("f4"),5126,"SCALAR",mm=True)
        for o in L:
            for k,seq in o.anim.get(cn,{}).items():
                S=np.array([smooth([(t,list(v) if hasattr(v,"__iter__") else [v]*3) for t,v in seq],f/kit.FPS) for f in range(F+1)])
                if k=="loc": v=up(S+np.array(list(o.p["r_location"]))); ty,p="VEC3","translation"
                elif k=="scale": v=np.stack([S[:,0],S[:,2],S[:,1]],1); ty,p="VEC3","scale"
                else:
                    v=[]
                    for e in np.radians(S)/2:
                        (sx,sy,sz),(cx,cy,cz)=np.sin(e),np.cos(e); w,x,y,z=cx*cy*cz+sx*sy*sz,sx*cy*cz-cx*sy*sz,cx*sy*cz+sx*cy*sz,cx*cy*sz-sx*sy*cz; q=np.array([x,z,-y,w]); v.append(-q if v and v[-1]@q<0 else q)
                    v=np.array(v); ty,p="VEC4","rotation"
                an["samplers"].append(dict(input=ti,interpolation="LINEAR",output=acc(v.astype("f4"),5126,ty))); an["channels"].append(dict(sampler=len(an["samplers"])-1,target=dict(node=idx[id(o)],path=p)))
        if an["channels"]: J["animations"].append(an)
    if not J["animations"]: del J["animations"]
    J["accessors"]=AC; J["bufferViews"]=V; B.extend(b"\0"*(-len(B)%4)); J["buffers"]=[dict(byteLength=len(B))]; t=json.dumps(J,separators=(",",":")).encode(); t+=b" "*(-len(t)%4); path=os.path.join(kit.ASSETS,folder,name+".glb"); open(path,"wb").write(struct.pack("<4sII",b"glTF",2,28+len(t)+len(B))+struct.pack("<I4s",len(t),b"JSON")+t+struct.pack("<I4s",len(B),b"BIN\0")+bytes(B)); print("GLB",folder,name,sum(len(m["tri"]) for m in M),"triangles",os.path.getsize(path)//1024,"KB",[a["name"] for a in J.get("animations",[])])
from spear import smooth
def draw(path,target=(0,0,.5),span=9.0,yaw=0,pitch=52,W=760,H=560):
    y,p=math.radians(yaw),math.radians(pitch); b=np.array((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p))); r=np.array((math.cos(y),math.sin(y),0)); u=np.cross(b,r); Z=np.full((H,W),-1e9); I=np.zeros((H,W,3))+np.array((.36,.55,.22)); sun=np.array((-.55,-.25,.8)); sun/=np.linalg.norm(sun); k=W/span; T=np.array(target)
    for o in OB:
        q=o; hid=False
        while q: hid|=q.hide_render; q=q.parent
        if hid or not o.data: continue
        M=o.matrix_world.m; P=np.array([list(v.co) for v in o.data.vertices])@M[:3,:3].T+M[:3,3]; S=np.stack([(P-T)@r*k+W/2,H/2-(P-T)@u*k,(P-T)@b],1)
        for f in o.data.polygons:
            v=f.vertices; n=np.cross(P[v[1]]-P[v[0]],P[v[2]]-P[v[0]]) if len(v)==3 else np.cross(P[v[2]]-P[v[0]],P[v[-1]]-P[v[1]]); l=np.linalg.norm(n)
            if l<1e-12: continue
            n=n/l; n=n if n@b>0 else -n; kind=o.data.materials[f.material_index].name; s=1.35 if kind.startswith("glow") else .42+.22*max(0,n[2])+.62*max(0,n@sun); C=np.array([o.data.cols[i].color[:3] for i in f.loop_indices])
            if kind.startswith("glow_"): C=C*0+np.array(kit.lin(kit.GLOW[kind[5:]][0]))
            for ia,ib,ic in ears([P[q] for q in v]):
                a,bb,c=S[v[ia]],S[v[ib]],S[v[ic]]; x0,x1=int(max(0,min(a[0],bb[0],c[0]))),int(min(W-1,max(a[0],bb[0],c[0]))+1); y0,y1=int(max(0,min(a[1],bb[1],c[1]))),int(min(H-1,max(a[1],bb[1],c[1]))+1)
                if x1<=x0 or y1<=y0: continue
                d=(bb[1]-c[1])*(a[0]-c[0])+(c[0]-bb[0])*(a[1]-c[1])
                if abs(d)<1e-9: continue
                X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); A=((bb[1]-c[1])*(X-c[0])+(c[0]-bb[0])*(Y-c[1]))/d; B=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d; G=1-A-B; z=A*a[2]+B*bb[2]+G*c[2]; ok=(A>=0)&(B>=0)&(G>=0)&(z>Z[y0:y1,x0:x1])
                if ok.any(): Z[y0:y1,x0:x1][ok]=z[ok]; I[y0:y1,x0:x1][ok]=(C[ia]*A[...,None]+C[ib]*B[...,None]+C[ic]*G[...,None])[ok]*s
    e=np.clip(I,0,1); Image.fromarray((np.where(e<.0031,e*12.92,1.055*e**(1/2.4)-.055)*255).astype("uint8")).resize((W,H)).save(path)
def level(n):
    for o in OB: o.hide_render=(o.name=="Lv2" and n<2) or (o.name=="Lv3" and n<3)
base=name[:-5] if trim else name
import random; craft.RND.seed(7); getattr(sw6,base)(); out=os.path.join(R,"out","lite"); os.makedirs(out,exist_ok=True)
at=tuple(float(x) for x in opt.get("at","0,0,.5").split(",")); span=float(opt.get("span",9)); yaw=float(opt.get("yaw",0)); pitch=float(opt.get("pitch",52))
print("tris",kit.tris(),"roots",[o.name for o in OB if not o.parent])
if trim:
    T={o.name:o for o in OB}; pose("idle",0) if False else pose(None); made=getattr(sw6,name)(T); parts={}
    for n,L in made.items(): o=join(L,n); parts[n]=o
    cnt={}
    for n,o in parts.items():
        cnt[n[:2]]=cnt.get(n[:2],0)+sum(len(p.vertices)-2 for p in o.data.polygons); host=n.partition("_")[2]
        if host: assert host in T,host
    print(cnt); left=[o.name for o in OB if not o.parent and o.name not in ("Foot","Base") and o not in parts.values()]; print("left",left)
    if GLB:
        keep=list(OB); own=list(parts.values())
        for n,o in parts.items():
            if n.partition("_")[2]: pass          # made where its host rests: the game hangs it on by that
        base_p=[o for o in OB if o not in own]; OB[:]=[o for o in keep]; allow=set(map(id,own)); glb.only=allow; CL.clear(); glb("upgrades",base); glb.only=None
    for v in views:
        for n,o in parts.items(): o.hide_render=n[:2] not in v
        for q in ("Lv2","Lv3"): pass
        draw(os.path.join(out,"%s_%s.png"%(base,v)),at,span,yaw,pitch)
else:
    for v in views:
        level(int(v) if v.isdigit() else 3); c,t=(None,0) if v.isdigit() else ("fire",float(v[1:])) if v[0]=="f" and ":" not in v else (v.split(":")[0],float(v.split(":")[1])); pose(c,t) if c else pose("idle",0); draw(os.path.join(out,"%s_%s.png"%(base,v.replace(":","_"))),at,span,yaw,pitch)
