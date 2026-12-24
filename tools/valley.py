"""THE VALE: the first level, a valley between two high ridges, exactly as in concept/round6/blend.jpg. Builds the land from big landforms and writes game/scripts/valley.gd.
python tools/valley.py          -> writes valley.gd, checks the rules, prints the room, draws out/valley_map.png
python tools/valley.py eye      -> also draws the land as blocks from the picture's camera: out/valley_eye.png (and half over the picture: out/valley_over.png)
All shapes are in the units of the picture's camera (x to the right, z towards the player; a hexagon is 1.5 x 1.73; the camera looks at x 28.5, z 20). The land starts at x -6, z -17.3.
The picture is far deeper than a map can be, so everything behind z 8 is pushed together towards the player. Change the outlines, not single hexagons."""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import room
from room import nxt,ring
W,H=46,34; S3=3**.5; OX,OZ=6.0,10*S3          # where the picture's zero point lies in the game's world
cells=[(c,r) for r in range(H) for c in range(W)]
xz=lambda v:(1.5*v[0]-OX,S3*(v[1]+.5*(v[0]&1))-OZ)
def cell(x,z): return min(cells,key=lambda v:(xz(v)[0]-x)**2+(xz(v)[1]-z)**2)
# ---- brushes
def curve(p,n=10,closed=False):          # a smooth line through the points (Catmull-Rom); points may carry a width: (x, z, w)
    q=[p[-1]]+list(p)+[p[0],p[1]] if closed else [p[0]]+list(p)+[p[-1]];o=[]
    for i in range(1,len(q)-2):
        for k in range(n):
            t=k/n;a,b,c,d=q[i-1:i+3]
            o.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in range(len(b))))
    return o if closed else o+[p[-1]]
def near(l,x,z):          # distance to a line, how far along it (units), and its width there
    b=(1e9,0,0);s=0
    for i in range(len(l)-1):
        (ax,az),(bx,bz)=l[i][:2],l[i+1][:2];dx,dz=bx-ax,bz-az;n=math.hypot(dx,dz) or 1e-9
        t=max(0,min(1,((x-ax)*dx+(z-az)*dz)/n/n));d=math.hypot(x-ax-dx*t,z-az-dz*t)
        if d<b[0]: b=(d,s+t*n,l[i][2]+(l[i+1][2]-l[i][2])*t if len(l[i])>2 else 0)
        s+=n
    return b
def inside(p,x,z):
    k=False;j=len(p)-1
    for i in range(len(p)):
        if (p[i][1]>z)!=(p[j][1]>z) and x<(p[j][0]-p[i][0])*(z-p[i][1])/(p[j][1]-p[i][1])+p[i][0]: k=not k
        j=i
    return k
def blob(x,z,cx,cz,rx,rz,turn=0):          # below 1 inside an ellipse
    a=math.radians(turn);dx,dz=x-cx,z-cz;u,v=dx*math.cos(a)+dz*math.sin(a),-dx*math.sin(a)+dz*math.cos(a)
    return math.hypot(u/rx,v/rz)
LAND=[]          # the landforms in the order they are laid on each other: (level, outline)
def left(l,*p): LAND.append((l,curve(list(p))+[(-120,90),(-120,-90)]))          # everything to the left of a line drawn from far to near
def right(l,*p): LAND.append((l,curve(list(p))+[(120,90),(120,-90)]))
def form(l,*p): LAND.append((l,curve(list(p),closed=True)))
def oval(l,cx,cz,rx,rz,turn=0): a=math.radians(turn);LAND.append((l,[(cx+rx*math.cos(t)*math.cos(a)-rz*math.sin(t)*math.sin(a),cz+rx*math.cos(t)*math.sin(a)+rz*math.sin(t)*math.cos(a)) for t in [k*math.pi/18 for k in range(36)]]))
# ---- what each level looks like: turf, deep green, turf, turf, brown rock (4), grey crag (5 to 9), snow
LOOKS=[0,1,0,0,3,4,4,4,4,4,5,5,5,5,5,5,5]
# ==== LEFT, from the meadow up to the crest
left(1,(20,-48),(20.5,-20),(20.5,-12),(20.5,-6),(19.5,-1.5),(16.5,4),(15.5,8),(12.5,11.5),(9.5,15),(8.3,18.5),(9,22),(12.5,24.5),(15,27),(15.6,33),(15.5,38),(15,50))
left(2,(19.5,-48),(20,-20),(19,-9),(19.5,-5),(17.5,-1),(15,2.5),(14,6.5),(10,11),(7.2,13.5),(5.8,17),(7,21.5),(9.8,25),(12.2,28.5),(12.8,33),(12.5,38),(12,50))
left(4,(19,-48),(18.5,-20),(17.5,-8),(16.8,-2),(13.8,1.5),(12.2,6),(8.5,10),(5.2,12.5),(3.8,17),(5.5,22),(8.5,26),(10.4,30),(10.8,35),(9.5,41),(9,50))
left(7,(18.5,-48),(18,-20),(16.5,-6),(15.3,-2.5),(11.8,2),(9.5,5.5),(5.8,7.8),(3.4,11.5),(2.4,16.5),(4.8,21.5),(7.6,24.5),(8.6,28.5),(9.9,32.5),(8.8,36.5),(6.2,40),(5,50))
form(5,(8.0,9.8),(10,12.2),(12.4,11.8),(13.6,8.6),(15,5.5),(14.4,2),(11.5,3),(9.2,6.2))          # the broken-off steps at its foot: a low row and a higher one behind it
form(6,(8.6,7.6),(11,8.6),(13,5.4),(14,1),(11.5,2),(9.2,5))
form(5,(15,-1),(17.5,-1.6),(20.6,-4),(20.6,-6.6),(17.5,-7.5),(15,-5))          # the spur that points to the far tables
form(7,(14,-2.6),(16.4,-3),(17.6,-5),(17,-7.4),(14.6,-6))
form(9,(-5.4,8.4),(-1,6),(3,4.4),(6.6,2.8),(9.4,1),(12.4,-1.6),(13,.4),(10.4,3.2),(7.2,5.6),(3,7.4),(-.6,10.2),(-3.4,12.6))          # a long ledge under the glacier
left(10,(17,-48),(16.8,-20),(15,-9),(14.8,-4.5),(11.5,-3),(8.8,-.6),(6.4,.6),(3,1.8),(-.6,3.4),(-3.6,7.4),(-4,15),(-2,21),(.4,25),(.8,30),(-1,36),(-3.5,41),(-5,50))
left(13,(20.8,-48),(21,-20),(20.6,-14.6),(17,-12),(14.6,-9.5),(16.6,-7),(17.2,-4.4),(14.8,-2.6),(11,-3),(8.6,-6),(4,-10.5),(-2,-11.5),(-9,-8),(-9.5,2),(-5,7),(-4.6,10),(-9,13),(-8.6,18),(-4.2,22),(-3.4,26.5),(-8.6,30),(-9,34),(-5,38),(-8,50))
# ==== RIGHT, from the river up to the crest
right(1,(36,-48),(37.4,-20),(38,-12),(37.4,-7),(38.6,-3),(41.4,.4),(41.6,5),(39.4,8.5),(38.8,13),(38.6,17.5),(38,21),(40,24.5),(41.4,28),(43,31.5),(43.4,36),(44.5,41),(45,50))
right(2,(37,-48),(38,-20),(39,-12),(38.6,-8),(39.4,-4),(43.2,-1.4),(47,-.8),(51,4),(50.6,16),(49.8,18.8),(46,20.2),(42.8,21.6),(43.2,24.8),(45.4,28),(46.8,32),(48,36),(50,41),(51,50))
right(3,(37.4,-48),(38.4,-20),(40,-12),(39,-8.5),(40,-4.6),(44,-1.8),(47,-1),(51,4),(50.8,16),(50.4,19),(47.6,21.4),(47.2,25),(47.8,28),(49.6,31.4),(51.4,35),(53,41),(54,50))
right(4,(37.8,-48),(38.8,-20),(41,-12),(42,-8.5),(44,-5),(47.5,-3.2),(49.8,-1),(50,4),(49.4,13),(49.4,16),(50.6,18.6),(48,21.2),(47.4,25),(49.2,28.2),(52.6,30.6),(55,34),(57,41),(58,50))
form(3,(44.6,-1),(48.4,-1.8),(50,1),(48.4,5),(46.8,8.6),(47.4,13),(47.6,15.6),(45.8,17.8),(43,17.6),(41.2,15.6),(41.6,12.6),(43,9),(44.2,4.6),(43.8,1.6))          # the high green terrace: the second road runs on it, sheer on every side
form(6,(41.6,-9),(42,-6.8),(44.2,-5.2),(46.4,-4.4),(47.2,-6.5),(44,-9))          # low pillars at the foot of the crag
form(7,(50.2,-2.6),(50,1.6),(48,5.6),(47.2,9),(47.8,13),(49.6,16.4),(50.6,18.8),(51.8,17.6),(51.6,13.4),(51.8,9.4),(53.4,6),(54,-4))          # steps right of the fall
form(9,(51.6,-3.4),(51.6,1),(51,4.6),(53,6.6),(56,7),(58,2),(57,-5))
form(9,(1.4,20.4),(3.4,22.8),(5.6,26.4),(6.4,30.6),(5,34.6),(1.6,37),(-1.6,34),(-2.4,26),(-1.4,21))          # a second step on the broad left terrace
right(8,(62,13.6),(57.4,17),(52.6,19),(50.4,21.2),(50,24),(51.4,27),(54.4,28.4),(58.2,29.6),(60.6,33),(61.6,38),(62,50))          # the near crag
right(11,(61,12),(59.6,15.4),(60.4,19.6),(62.6,24),(64,28),(64.4,36),(66,50))
form(12,(54,7.4),(56.6,9.4),(59,8.8),(62,10.2),(80,11),(80,-10),(60,-8),(56.4,-2),(54.4,2.2),(53.4,5))          # the bastion
right(13,(38.4,-48),(38.8,-20),(39.4,-14.8),(41.6,-12.6),(43.4,-10.4),(42,-8.2),(43,-6),(46,-4.6),(49.4,-3.6),(53,-4),(56.4,-5.4),(60,-7.6),(72,-9))
# ==== the free landforms
TABLES={"left":(7,22.8,12.6,3.6,3.4,-10),"middle":(6,28.2,0.2,3.9,3.1,0),"right":(4,34.4,16.9,3.9,3.1,6),"far left":(5,24.0,-9.2,3.3,2.7,0),"far right":(5,36.4,-9.0,3.2,2.5,0)}
for k,(l,*o) in TABLES.items(): oval(l,*o)
oval(2,25.4,28.2,4.1,3.2,0)          # the watch hill
oval(1,35.2,9.0,3.6,2.6,-20); oval(2,35.4,9.0,2.2,1.6,-20)          # a green knoll in the meadow behind the bridge: the road bends round it
RIVER=curve([(29.0,-60,1.7),(29.0,-18,1.7),(29.2,-12,1.7),(30.0,-8,1.65),(32.2,-3.6,1.6),(33.1,1.5,1.55),(31.6,6,1.7),(28.7,10.6,1.75),(27.3,15.6,1.65),(28.8,20,1.8),(32.2,23.6,2.3),(34.3,28,2.8),(34.6,33,3.1),(32.4,38.5,3.3),(29,46,3.6),(27,58,4)])
STREAM=curve([(44.4,.4,.9),(41.6,1.0,.9),(38.2,2.6,.9),(33.6,4.4,1.0)])
FORDS=[(29.3,20.0,1.5)]          # one row of shallows: digging it sends them round
CASTLE=cell(17.5,30)
def paint(v):
    x,z=xz(v); l=0
    for h_,p in LAND:
        if inside(p,x,z): l=h_
    if blob(x,z,17.2,30.3,6.4,5.0,-12)<1: l=max(l,1)          # the castle's green
    dr,_,wr=near(RIVER,x,z)
    if dr<wr: l=-1
    if dr<max(.95,wr-1.0): l=-2          # deep all the way, so nobody wades but at the ford
    if l==-2 and any(math.hypot(x-a,z-b)<r for a,b,r in FORDS): l=-1
    ds,_,ws=near(STREAM,x,z)
    if ds<ws and 0<=l<3 and x<44.4: l=-1
    return l
h={v:paint(v) for v in cells}
# ---- clean: no hexagon stands alone, no crumbs
def tidy(keep=()):
    for _ in range(6):
        ch={}
        for v in cells:
            n=[h[u] for u in ring(v) if u in h]
            if v in keep or n.count(h[v])>=2 or (h[v]<0 and sum(x<0 for x in n)>1): continue
            best=max(set(n),key=lambda l:(n.count(l),-abs(l-h[v])))
            if n.count(best)>n.count(h[v]): ch[v]=best
        if not ch: break
        h.update(ch)
    seen=set()
    for v in cells:
        if v in seen: continue
        st=[v];seen.add(v);g=[]
        while st:
            u=st.pop();g.append(u)
            for w in ring(u):
                if w in h and w not in seen and h[w]==h[u]: seen.add(w);st.append(w)
        if len(g)<5 and h[v]>=0 and not set(g)&set(keep):
            n=[h[w] for u in g for w in ring(u) if w in h and w not in g]; l=max(set(n),key=n.count)
            for u in g: h[u]=l
tidy()
# ==== small things laid by hand after the cleaning: (level, points). Each point is the hexagon there.
def put(l,*p):
    o=[cell(*q) for q in p]
    for v in o: h[v]=l
    return o
def line(a,b):          # the hexagons on a straight line
    o=[];n=int(math.dist(a,b)*4)
    for i in range(n+1):
        v=cell(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n)
        if v not in o: o.append(v)
    return o
top=lambda l,*o:[v for v in cells if h[v]==l and blob(*xz(v),*o)<1.05]
MOOR=[v for k,(l,*o) in TABLES.items() for v in top(l,*o)]
# the natural bridge: from the green terrace to the right table, and over the river to the left one
BRIDGE=[];UNDER={}
def bridge(a,b,levels):
    c=[v for v in line(a,b) if v not in MOOR and h[v]<3]
    for i,v in enumerate(c): UNDER[v]=h[v];h[v]=levels[min(len(levels)-1,round(i*(len(levels)-1)/max(1,len(c)-1)))];BRIDGE.append(v)
bridge((41.4,15.2),(37.6,16),[4,4]); bridge((30.6,15.6),(26.4,13.6),[5,5,6,6])          # flat bands: the steps lie at the tables, only one on the way
# stairs of rock down from a table: from hexagon p on in direction d, two hexagons to a step (the second one in direction e)
STEPS=[]
def stair(p,d,levels,e):
    v=cell(*p)
    for l in levels:
        for u in (v,nxt(v,e)):
            if u in h and u not in MOOR and u not in BRIDGE and h[u]<l: h[u]=l;STEPS.append(u)
        v=nxt(v,d)
stair((18.0,11.2),3,[6,6],0); stair((18.0,13.0),4,[5],3); stair((16.5,15.6),3,[4],2); stair((18.0,18.2),2,[3],1); stair((16.5,19.0),4,[2,1],3)
stair((24.0,1.0),4,[5,4,3,2,1],3); stair((21.4,-7.0),3,[4,3,2,1],4); stair((38.2,-6.4),2,[4],3); put(2,(40.4,-3.4),(41.8,-2.6)); put(1,(39.0,-2.4),(40.4,-1.6))
STEPS=[v for v in STEPS if h[v]>2]; MOOR+=STEPS
for v in cells:
    if h[v]==5 and v not in MOOR and blob(*xz(v),39.4,-12.6,1.6,2.4)<1: h[v]=6
# single pillars that kept standing on the snow
put(12,(-3.4,5.2),(-4.8,4.6),(-4.6,6.2)); put(11,(-1.6,4.6)); put(12,(9.2,-1.6),(10.6,-2.6)); put(11,(10.4,-1)); put(15,(8.4,-8.6),(9.6,-9.6),(9.4,-7.8)); put(14,(13,-9),(11.6,-10)); put(16,(3,-15.4),(4.5,-14.8),(3.4,-13.6)); put(15,(-3,-13.8),(-1.6,-13.4)); put(15,(-6,-11.2),(-4.6,-12)); put(14,(15.4,-13.4)); put(12,(-4.5,12.4),(-4.5,14.2)); put(12,(-3,19))
put(14,(57,3),(58.4,3.8)); put(15,(59,-8.6),(60.2,-9.4),(60,-10.8)); put(15,(44.6,-9.4),(46,-10.2)); put(14,(56.4,6.6)); put(13,(60,15),(61,16.4))
ICE=[v for v in cells if h[v]==10 and inside(curve([(-6.4,-4.6),(-1.5,-9),(4.4,-7.8),(8.4,-4.2),(8.2,-.6),(6.4,1.4),(3,2.8),(0,4),(-3.4,2)],closed=True),*xz(v))]
import random
_r=random.Random(5)
for v in ICE: h[v]=10          # one bowl; the ground shader tilts it up to the rocks behind (High.corners)
for v in {w for i in ICE for u in ring(i) for w in [u]+ring(u)}-set(ICE):          # it hangs over a clear drop in front, and snowy pillars of many heights hold it on the other three sides
    if h.get(v)==9: h[v]=7
    elif h.get(v,0)>9: h[v]=(_r.choice([11,12,12,13]) if xz(v)[1]>-3 else _r.choice([13,14,14,15,16])) if any(u in ICE for u in ring(v)) else _r.choice([12,13,13,14])
for v,l in {(4,12):5,(5,12):5,(5,13):5,(5,14):6,(6,14):6,(6,15):6,(6,13):7}.items(): h[v]=l          # a gully in front of the glacier, open toward the valley: there its one long frozen fall hangs
TARN={"cells":[v for v in cells if blob(*xz(v),52.4,-6.6,3.4,2.0,8)<1]+[cell(49.6,-4.4)],"level":13}
for v in TARN["cells"]: h[v]=13
LAWN=[v for v in cells if v not in TARN["cells"] and any(u in TARN["cells"] for u in ring(v)) and h[v]>11]          # grass round the high lake
for v in LAWN: h[v]=13
POOL={"cells":[cell(48.6,-1.9),cell(47.2,-1.2),cell(45.7,-.4)],"level":3}          # where the big fall lands, before the small one
for v in POOL["cells"]: h[v]=3
for v in {u for w in POOL["cells"] for u in ring(w)}-set(POOL["cells"]):          # a wall of rock behind the pool: nobody comes to the ledge that way, the high terrace has one way out, the bridge
    if xz(v)[1]<-.6-.45*(xz(v)[0]-45.7) and h[v]<6: h[v]=6
FALLS=[{"top":cell(49.6,-4.4),"foot":cell(48.6,-1.9),"wide":1.4},{"top":cell(45.7,-.4),"foot":cell(44.2,.6),"wide":1.0}]
h[FALLS[1]["foot"]]=-1
put(0,(30,17.3))          # a bit of bank under the bridge
# the snow is no plain: small groups of pillars all over the crest, as in the picture; clear of the ice, the high lake and the falls, and never at the brow in front of them
_r=random.Random(11);_keep=set(ICE)|set(TARN["cells"])|set(LAWN)|set(POOL["cells"])|{x["top"] for x in FALLS};_near={w for i in _keep for u in ring(i) for w in [u]+ring(u)}
_snow=[v for v in cells if 12<=h[v]<=13 and v not in _near and not any(abs(xz(v)[0]-x)<4.5 and 0<xz(v)[1]-z<9 for x,z in((52.4,-6.6),(-.5,-6)))]
_brow={v for v in _snow if any(h.get(w,99)<11 for u in ring(v) for w in ring(u))}
for v in _snow:          # groups of two to four, each pillar as high as it likes: many near the brow, few in the drifts behind it
    if _r.random()>(.075 if v in _brow else .022): continue
    base=h[v];g=[v]
    for _ in range(_r.choice([1,2,2,3])): g.append(_r.choice([u for u in ring(_r.choice(g)) if u in _snow] or [v]))
    for u in set(g): h[u]=min(16,base+_r.choice([1,1,2,2,3]))
for v in _snow:          # and a brow that is broken here and there
    if h[v]==13 and any(h.get(u,99)<10 for u in ring(v)) and _r.random()<.34: h[v]=_r.choice([11,12,12])
# the grey terraces are no plates either: a front of broken steps, and short rows of pillars that stand a little higher behind it
_r=random.Random(23);_grey=[v for v in cells if 7<=h[v]<=9 and v not in MOOR and v not in STEPS and v not in BRIDGE and v not in _near and (xz(v)[0]<13 and xz(v)[1]>12 or xz(v)[0]>48)]
_was={v:h[v] for v in _grey}
for v in _grey:
    edge=any(h.get(u,99)<_was[v]-1 for u in ring(v)); deep=not any(h.get(w,99)<_was[v]-1 for u in ring(v) for w in ring(u))
    if h[v]!=_was[v] or _r.random()>(.13 if edge else .10 if deep else .03): continue
    g=[v];by=_r.choice([-2,-1,-1]) if edge else _r.choice([1,1,2])
    for _ in range(_r.choice([1,2,3,4])): g.append(_r.choice([u for u in ring(_r.choice(g)) if u in _was and _was[u]==_was[v]] or [v]))
    if by>0 and _was[v]==9: by=-1          # ten and more is snow
    for u in set(g): h[u]=min(9,_was[u]+by)
# ==== BEYOND THE MAP: the valley runs on to the painted horizon (VISTA rows, board.gd draws them). Nobody plays there, so it has forms of its own:
# the eye follows the river between broken walls and terraces right up to the feet of the kings.
VISTA=14
LAND,_near_land=[],LAND
left(1,(23.4,-16),(22.6,-19),(21.4,-22),(22.4,-25),(24.8,-27.5),(26.2,-30),(26.4,-33),(25.6,-36.5),(26.4,-40),(26.2,-60))
left(2,(20.9,-16),(21.2,-19),(20.4,-21.6),(20.6,-24.6),(23.2,-27),(24.6,-29.6),(25.4,-32),(24.4,-37),(25,-41),(25,-60))
left(4,(20.9,-16),(20.2,-19),(19.2,-22),(19.9,-24.6),(22.4,-27),(22.6,-30),(22.4,-32),(22.8,-38),(23.4,-41),(23.4,-60))
left(6,(20.9,-16),(20.6,-18.4),(18.2,-21.4),(18.8,-24),(21.6,-26.4),(21.7,-29.2),(20.2,-31.6),(20.4,-35),(20.6,-38),(22.6,-40),(22.6,-60))
left(9,(20.8,-16),(20.3,-18),(17.6,-20.6),(17.4,-23.6),(20.4,-26),(20.6,-28.6),(18.6,-31),(18.8,-35),(19.8,-38),(21.6,-40),(21.6,-60))
left(13,(20.8,-16),(19.8,-17.8),(16.4,-20),(15.6,-23),(18.6,-25.6),(19.3,-28),(17.2,-30.4),(16.8,-34),(18.6,-37),(20.4,-39.6),(20.4,-60))
right(1,(35.4,-16),(35.8,-18.5),(34.8,-21),(32.2,-23),(31.2,-25.4),(33.6,-28),(34.4,-31),(33.2,-36),(32.6,-40),(32.6,-60))
right(2,(38.4,-16),(37.6,-18.5),(37.2,-21),(34.8,-23.2),(33.4,-25.4),(35.2,-27.6),(36.2,-30),(34.4,-33),(34.2,-37),(33.8,-41),(33.8,-60))
right(4,(38.4,-16),(38.2,-18.6),(38.9,-21),(36.6,-23.4),(35.6,-25.6),(37,-28),(37.6,-31),(36.4,-33),(36,-38),(35.2,-41),(35.2,-60))
right(6,(38.4,-16),(38.4,-18.6),(39.8,-20.8),(38,-23.4),(37,-25.8),(38.2,-28.2),(39.2,-31),(38.8,-35),(38.2,-38),(36.2,-40),(36.2,-60))
right(9,(38.5,-16),(38.8,-18),(41,-20.4),(39.8,-23.4),(38,-26),(39.4,-28.4),(40.6,-31),(40.2,-35),(39,-38),(37.2,-40),(37.2,-60))
right(13,(38.5,-16),(39.2,-17.6),(42.6,-19.6),(41.8,-23),(39.4,-25.8),(41,-28.2),(42.4,-31),(42,-35),(40.4,-37),(38.4,-39.6),(38.4,-60))
form(11,(19.6,-24.4),(21,-26),(20.8,-28),(18.8,-27.4)); form(11,(37.6,-24.4),(39.4,-24),(39.6,-26.8),(37.8,-27))          # buttresses, a step lower than the crest
FAR_LAND,LAND=LAND,_near_land
FAR_RIVER=curve([(29.0,-14,1.7),(28.9,-17.6,1.75),(28.2,-20.6,2.1),(27.7,-23.8,2.7),(28.6,-27,2.5),(30.2,-30,2.0),(30.4,-33,2.0),(29.6,-36,2.0),(29.0,-39,2.3),(29.2,-43,2.6),(29.2,-60,2.8)])
FAR_ISLES=[(28.3,-24.8,1.0)]
def paint_far(v):
    x,z=xz(v);l=0
    for h_,p in FAR_LAND:
        if inside(p,x,z): l=h_
    dr,_,wr=near(FAR_RIVER,x,z)
    if dr<wr and l<9: l=-2 if dr<max(.95,wr-1.0) else -1
    if any(math.hypot(x-a,z-b)<r for a,b,r in FAR_ISLES): l=0
    return l
def far(x,z): r=[(c,r) for r in range(-VISTA,0) for c in range(W)]; return min(r,key=lambda v:(xz(v)[0]-x)**2+(xz(v)[1]-z)**2)
KINGS=[[far(22.9,-35.6),3,.92],[far(35.9,-35.6),3,.92]]
OUT={}          # levels beyond the map laid by hand
for v,*_ in KINGS:          # each king stands on steps of rock
    for u in ring(v):
        for w in ring(u): OUT[w]=3
for v,*_ in KINGS:
    for u in [v]+ring(v): OUT[u]=4
for v in [k for k in OUT if near(FAR_RIVER,*xz(k))[0]<1.5]: del OUT[v]
for l,*q in ((4,(22.8,-19.6),(24.0,-19.9)),(3,(24.2,-21.0),(25.0,-19.4)),(4,(25.0,-28.6)),(3,(26.0,-29.6)),(4,(34.4,-20.0),(35.6,-20.4)),(3,(33.6,-20.9)),(4,(33.8,-26.6),(34.8,-26.2)),(3,(32.8,-27.4)),(3,(36.2,-19.4))):          # broken rocks and low pillars on the way
    for u in q: OUT[far(*u)]=l
GROVE=[v for v in [far(23.2+.75*i,-22.6-1.1*k) for i in range(4) for k in range(3)] if xz(v)[0]<25]          # the only trees out there: one group at the left wall
GROVE=sorted(set(GROVE)-set(OUT))[:7]
for v in cells:          # no lonely hexagon in the water
    if 0<=h[v]<2 and sum(h.get(u,0)<0 for u in ring(v))>4 and v not in BRIDGE: h[v]=-1
DOOR=nxt(CASTLE,2);GATE=nxt(DOOR,2);MARSHAL=nxt(GATE,4)
for v in [CASTLE]+ring(CASTLE): h[v]=1
h[GATE]=1          # level with the doorstep: the stair comes later on the road, not at the gate
# ---- what stands where
SPAWN=[(29,8),cell(47.2,1.6)]          # the red gate where the picture has it: on open green ground behind the stream
f={"CASTLE":[CASTLE],"GATE":[GATE],"SPAWN":SPAWN,"MARSHAL":[MARSHAL],"FOREST":[],"CRYSTAL":[],"ROCKS":[],"BRIDGE":BRIDGE,"ICE":ICE,"TARN":TARN["cells"]+POOL["cells"]}
HIGH_ROAD=[(29,19),(28,19),(27,18),(26,19),(25,19)]          # among equally short ways the walkers take these: along the back edge of the right table, so its front stays one big place to build
room.LIKED=set(HIGH_ROAD)
way=lambda g,a,cl=1,fl=False:room.path(g,b,a,GATE,cl,fl,UNDER)
def forest(*b): f["FOREST"]+=[v for v in cells if 0<=h[v]<4 and any(blob(*xz(v),*e)<1 for e in b) and v not in f["FOREST"] and v not in MOOR+BRIDGE]
forest((49.8,35.4,5.2,4.4,-20),(45.5,38.5,5,3,0)); forest((11.6,16.6,3.6,2.9,20))
OAKS=[v for v in (cell(46.5,35.5),cell(13,17.5),cell(50.5,36.5)) if v in f["FOREST"]]
f["CRYSTAL"]=[cell(38.6,8.6),cell(17.4,3.4),cell(41.6,24.4)]
f["ROCKS"]=[cell(24.0,35.2),cell(43.5,33.6),cell(20.6,2.4)]
def cam(x,z,d): return [round(x+OX,1),round(z+OZ,1),d]
LOOK=(27.0,26.2);NORMAL=36.0;FAR=80.0;STAND=(28.5+OX,2.5,round(20+OZ,2),46.0)
START=cam(*LOOK,NORMAL)
VIEWS={"day":START,"night":START,"turn":START,"dusk":START,"hero":START,"mid":cam(28,20,26),"far":cam(30,2,30),"close":cam(20,29,14),"fight":cam(31,19,20),"place":START,"ford":cam(29,20,18),"castle":cam(18,29,20),"hill":cam(25,28,20),"left":cam(22.5,13,22),"right":cam(34.5,17,20),"middle":cam(28.5,0,22),"bridge":cam(33,15.5,22),"falls":cam(47,1,24),"tarn":cam(52,-5,20),"glacier":cam(2,-1,24),"kings":cam(29.5,-11,24),"terraces":cam(43,22,24),"crest":cam(58,4,24),"pass":cam(30,-9,26)}          # demo.gd takes the last one whose name is in the word, so "mid" stands before "middle"
# ---- the rules
bad=[]
def ok(c,t):
    if not c: bad.append(t)
b=room.walls(f)
for n,g in f.items():
    for v in g: ok(v in h and h[v]>=0,f"{n} {v} not on dry land")
ok(len({h[v] for v in [CASTLE]+ring(CASTLE)})==1,"castle not level"); ok(abs(h[GATE]-h[DOOR])<=1,"gate step too high")
alls=[v for n,g in f.items() for v in g]; ok(len(alls)==len(set(alls)),"two things on one hexagon")
for i,s in enumerate(SPAWN):
    for cl,fl in((1,False),(2,False),(1,True)): ok(way(h,s,cl,fl),f"no way from gate {i} climb {cl} float {fl}")
SPAWN_DIR=[ring(p[0]).index(p[1]) if len(p)>1 else 3 for p in (way(h,x) for x in SPAWN)]
rows=[[h[c,r] for c in range(W)] for r in range(H)]
m=room.measure(rows,dict(f,UNDER=UNDER))
if m["road"][0]: ok(24<=len(m["road"][0])<=42,f"river road {len(m['road'][0])} long")
if m["road"][1]: ok(set(BRIDGE)&set(m["road"][1]),"the high road misses the bridge")
for k,(l,*o) in TABLES.items():
    t=top(l,*o); foot=any(room.path(h,b,GATE,v,1,False,UNDER) for v in t if v not in b); n7=sum(all(u in t for u in ring(v)) for v in t); print(f"table {k}: {len(t)} hexagons, level {l}, {n7} places for seven, on foot {'yes' if foot else 'NO'}"); ok(7<=len(t)<=15,f"table {k} has {len(t)}")
# ---- a handsome set of buildings: what, where about, level 1 or 2, on which height; each takes the nearest hexagon that fits. The first 11 are the second day's.
WISH=[("archer",26,26.6,2,2),("archer",22.6,14.6,2,7),("cannon",24.4,28.6,1,2),("knight",25.6,21.6,2,0),("spire",32.6,17.4,2,4),("frost",28.0,22.6,1,0),("farm",21,36.5,1,0),("farm",24,38,1,0),("lumber_camp",15.4,17.4,1,0),("mine",11.6,27,1,2),("mana_well",41.6,24.4,1,None),
("archer",36.4,17.4,2,4),("cannon",36,22.6,1,0),("knight",37,24,1,0),("spire",46,23.6,1,2),("archer",45.6,14,1,3),("cannon",28.4,0,1,6),("archer",30.4,1.2,2,6),("archer",2,17,1,7),("mana_well",38.6,8.6,1,None),("frost",36.6,4,1,0),("lumber_camp",42.6,37,1,0),("farm",18.4,24.4,1,0),("archer",24,-9,1,5)]
ways=[]          # how far one or two orders to the land bend the road
def after(**k):
    g=dict(h);g.update(k["ch"]);return [len(way(g,x)) for x in SPAWN]
R=m["road"][0];round_=set(u for v in R for u in ring(v) if u in h)|set(R)
if "eye" not in sys.argv:
    for v in sorted(round_):
        if v in b or v==GATE or v in SPAWN: continue
        for s in(1,-1):
            if -2<=h[v]+s<=9 and not(s<0 and h[v]==0 and not any(h.get(u,0)<0 for u in ring(v))):
                n=after(ch={v:h[v]+s})[0]
                if n and n-len(R)>=2: ways.append((n-len(R),v,h[v],s))
ways.sort(reverse=True)
used=set(m["on"]);SHOW=[]
for what,x,z,l,want in WISH:
    def fits(v):
        if v in used or v in SPAWN or v==GATE or v in BRIDGE: return False
        if what=="mana_well": return v in f["CRYSTAL"]
        if v in b or h[v]!=want: return False
        n=[u for u in ring(v) if u in h]
        return not (what=="mine" and not any(LOOKS[max(0,h[u])]>=3 for u in n) or what=="lumber_camp" and not any(u in f["FOREST"] for u in n))
    c=[v for v in cells if fits(v)]
    if not c: bad.append("no place for "+what);continue
    v=min(c,key=lambda v:math.dist(xz(v),(x,z)));used.add(v);SHOW.append([what,*v,l]); ok(math.dist(xz(v),(x,z))<4,f"{what} landed far from {x},{z}")
free=lambda x,z,l:min((v for v in m["free"] if h[v]==l and [*v] not in [s[1:3] for s in SHOW]),key=lambda v:math.dist(xz(v),(x,z)))
fords=[v for v in R if h[v]==-1 and any(math.dist(xz(v),(a,z_))<r+1 for a,z_,r in FORDS)]
ok(fords,'the river road misses the ford')
dug=dict(h)
for v in fords:
    dug[v]=-2
other=way(dug,SPAWN[0]); print("way round when the ford is dug:",len(other) if other else None)
TRY={"tower":free(22,24,0),"ford":fords[-1] if fords else GATE,"farm":free(26,36,0),"ghost":free(25,28,2)}
# ---- write
def vs(l): return "["+", ".join("Vector2i(%d, %d)"%v for v in l)+"]"
def vv(v): return "Vector2i(%d, %d)"%tuple(v)
def gd(o): return str(o).replace("'",'"')
BACK=16;SIDE=8          # how far the land beyond the map is given: hexagons behind it, and on the other sides
def beyond():
    o=[]
    for r in range(-BACK,H+SIDE): o.append([h[c,r] if (c,r) in h else BEYOND[c,r] for c in range(-SIDE,W+SIDE)])
    return o
BEYOND={(c,r):OUT.get((c,r),paint_far((c,r)) if r<0 else paint((c,r))) for r in range(-BACK,H+SIDE) for c in range(-SIDE,W+SIDE) if (c,r) not in h}
for _ in range(4):          # no crumbs out there either
    ch={}
    for v in BEYOND:
        n=[x for x in (BEYOND.get(u,h.get(u)) for u in ring(v)) if x is not None]
        if v[1]<0 and v not in OUT and not any(math.hypot(xz(v)[0]-a,xz(v)[1]-b)<r for a,b,r in FAR_ISLES) and n.count(BEYOND[v])<2 and len(n)>3: ch[v]=max(set(n),key=lambda l:(n.count(l),-abs(l-BEYOND[v])))
    BEYOND.update(ch)
def main():
    root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    draw(os.path.join(root,"out","valley_map.png"))
    if "eye" in sys.argv: eye(root)
    print(room.report(m)); print("wood",len(f["FOREST"]),"| ford cells",fords,"| one order lengthens the river road by (steps, where, level, up or down)",ways[:6]); print("RULES BROKEN" if bad else "rules ok",bad)
    t=f"""class_name Valley
## THE VALE: a valley between two high ridges, from the picture concept/round6/blend.jpg. The land of this level and nothing else: heights (-2..15) and what stands where. Columns run left to right, rows from far to near.
## Written by tools/valley.py: change the landforms there and run it again, not the numbers here.
const W := {W}
const H := {H}
const ROWS := [
"""+",\n".join("\t"+str(r) for r in rows)+f"""]
## The land beyond the map (nobody plays there): the same valley running on, {BACK} rows more behind and {SIDE} on the other sides. BEYOND[row + {BACK}][column + {SIDE}].
const BEYOND_BACK := {BACK}
const BEYOND_SIDE := {SIDE}
const BEYOND := [
"""+",\n".join("\t"+str(r).replace(" ","") for r in beyond())+f"""]
## What each level from 0 up looks like (see World.look): 0 turf, 1 deep green, 2 golden grass, 3 brown rock, 4 grey crag, 5 snow.
const LOOKS := {LOOKS}
## The castle covers its cell and the six around it; its gate looks down-right, so GATE is always two steps from CASTLE in direction 2, DOOR the step between.
const CASTLE := Vector2i{CASTLE}
const DOOR := Vector2i{DOOR}
const GATE := Vector2i{GATE}
## Enemy gate 0: the river road, from the green ground behind the stream. Gate 1: the high road, from the waterfall over the stone bridge and the tables.
const SPAWN := {vs(SPAWN)}
const SPAWN_DIR := {SPAWN_DIR}           ## the way each enemy gate looks (direction 0..5)
## Where walkers like to go if two ways are equally short: the high road keeps to the back edge of the right table.
const HIGH_ROAD := {vs(HIGH_ROAD)}
## The only trees beyond the map.
const GROVE := {vs(GROVE)}
const FOREST := {vs(f["FOREST"])}
const OAKS := {vs(OAKS)}        ## woods with a broad old oak among them
const CRYSTAL := {vs(f["CRYSTAL"])}
const MARSHAL := Vector2i{MARSHAL}
const ROCKS := {vs(f["ROCKS"])}
## Table tops: golden-brown cracked flat stone, whatever their level.
const MOOR := {vs(MOOR)}
## The natural stone bridge: ROWS holds the height one walks on, UNDER the level of what lies below (water or ground).
const BRIDGE := {vs(BRIDGE)}
const UNDER := {{{", ".join(f"{vv(v)}: {l}" for v,l in UNDER.items())}}}
## Glacier: walkable by nobody. LAWN: high ground around the lake that is turf, not snow.
const ICE := {vs(ICE)}
const LAWN := {vs(LAWN)}
## The high lake and the small pool at the foot of its fall, both level with the land around them. Walls for everyone.
const TARN := {{"cells": {vs(TARN["cells"])}, "level": {TARN["level"]}}}
const POOL := {{"cells": {vs(POOL["cells"])}, "level": {POOL["level"]}}}
## Falling water, the big one first: it leaves the top cell at its level and lands on the foot cell.
const FALLS := [{", ".join('{"top": %s, "foot": %s, "wide": %s}'%(vv(x["top"]),vv(x["foot"]),x["wide"]) for x in FALLS)}]
## Colossal stone kings: each covers its cell and the six around it, looks in this direction, and is so large. They stand beyond the map,
## where the valley runs on for VISTA rows to the horizon.
const KINGS := [{", ".join("[%s, %d, %s]"%(vv(v),d,z) for v,d,z in KINGS)}]
const VISTA := {VISTA}
## The camera: where it starts and how far it may go away; where it stands when it lifts its head to the horizon (x, height, z, distance).
const LOOK := Vector2({START[0]}, {START[1]})
const NORMAL := {NORMAL}
const FAR := {FAR}
const STAND := Vector4{STAND}
## The gap at the end of the valley (x, z), between the kings: sun and moon stand in it.
const NOTCH := Vector2({round(29.2+OX,2)}, {round(-16.5+OZ,2)})
## For pictures and tests: named views (x, z, distance), a handsome set of buildings ([what, column, row, level 1 or 2]; the first 11 are the second day's), and cells the click test uses.
const VIEWS := {gd(VIEWS)}
const SHOW := {gd(SHOW)}
const TRY := {{{", ".join(f'"{k}": Vector2i{v}' for k,v in TRY.items())}}}
"""
    open(os.path.join(root,"game","scripts","valley.gd"),"w",encoding="utf-8",newline="\n").write(t)
COL={-2:(30,80,150),-1:(95,185,215),0:(158,196,88),1:(104,152,66),2:(186,164,74),3:(150,104,70),4:(140,140,150),5:(240,244,248)}
def tint(v):
    l=h[v]
    if v in BRIDGE: return (214,204,186)
    if v in TARN["cells"]+POOL["cells"]: return (60,170,160)
    if v in ICE: return (170,220,240)
    if v in LAWN: return (150,190,90)
    if v in MOOR: return (190,140,72)
    return COL[LOOKS[l]] if l>=0 else COL[l]
def draw(p):
    from PIL import Image,ImageDraw
    k=20;im=Image.new("RGB",(int(W*1.5*k+k),int((H+1)*S3*k)),(20,20,24));d=ImageDraw.Draw(im)
    P=lambda v:((xz(v)[0]+OX+1)*k,(xz(v)[1]+OZ+.9)*k)
    for v in cells:
        x,y=P(v);d.polygon([(x+k*math.cos(a*math.pi/3),y+k*math.sin(a*math.pi/3)) for a in range(6)],fill=tuple(int(c*(.72+.28*h[v]/16)) for c in tint(v)) if h[v]>=0 else tint(v),outline=(60,60,50))
        for g,c in(("FOREST",(20,80,40)),("ROCKS",(70,70,80)),("CRYSTAL",(60,220,255)),("CASTLE",(40,60,200)),("SPAWN",(220,30,30)),("MARSHAL",(255,255,255)),("GATE",(255,220,60)),("KINGS",(60,40,90))):
            if v in f.get(g,[]): d.ellipse((x-11,y-11,x+11,y+11),fill=c)
    for i,r in enumerate(m["road"]):
        if r: d.line([P(v) for v in r],fill=(255,250,220) if i==0 else (255,190,140),width=7)
    for s in SHOW: x,y=P((s[1],s[2]));d.rectangle((x-9,y-9,x+9,y+9),fill=(250,240,240));d.text((x-6,y-6),s[0][:2],fill=(0,0,0))
    for v in cells: x,y=P(v);d.text((x-5,y+4),str(h[v]),fill=(30,30,30))
    im.save(p)
def eye(root):          # the land as blocks, seen by the picture's camera
    import boxes
    from PIL import Image
    road={v for r in m["road"] for v in r}; g=dict(h)
    for c in range(-SIDE,W+SIDE):
        for r in range(-BACK,H+2):
            if (c,r) not in g: g[c,r]=BEYOND[c,r]
    c_=lambda v:((224,208,176) if v in road and h[v]>=0 else tint(v)) if v in h else COL[LOOKS[g[v]]] if g[v]>=0 else COL[g[v]]
    col=[(*xz(v),l*.7 if l>=0 else -.28,(min([max(g[n],-1) for n in ring(v) if n in g]+[l])-1.2)*.7,c_(v)) for v,l in g.items()]
    x,z=xz(CASTLE);ex=[(x,z,2.0,.7,2.4,(236,232,224),6),(x,z,.9,2.4,5.1,(40,70,190),6)]
    for v,_,k in KINGS: x,z=xz(v);ex.append((x,z,1.7*k,1.4,1.4+15*k,(70,60,80),12))
    for v in SPAWN: x,z=xz(v);ex.append((x,z,.9,h[v]*.7,h[v]*.7+3,(220,30,30),6))
    for s in SHOW: v=tuple(s[1:3]);x,z=xz(v);ex.append((x,z,.5,h[v]*.7,h[v]*.7+2,(60,90,210),6))
    for v in f["FOREST"]: x,z=xz(v);ex.append((x,z,.6,h[v]*.7,h[v]*.7+1.8,(30,90,50),6))
    a=os.path.join(root,"out","valley_eye.png");e=math.radians(27)
    boxes.draw(a,col,(28.5,2.5+46*math.sin(e),20+46*math.cos(e)),(28.5,7.1,20),40,extra=ex)
    t=Image.open(PICTURE).convert("RGB").resize((1600,900));Image.blend(Image.open(a).convert("RGB"),t,.5).save(os.path.join(root,"out","valley_over.png"))
PICTURE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/concept/round6/blend.jpg"
if __name__=="__main__": main()
