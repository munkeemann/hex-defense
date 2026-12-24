"""Exact hex terrain grey-boxes for concept art: heights -2..+5, real pathfinding and range. Writes concept/round3/gb_*.png"""
import math, heapq, os
from PIL import Image, ImageDraw
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","concept","round3")
COL={-2:(38,84,140),-1:(98,160,190),0:(150,178,96),1:(126,160,78),2:(170,160,104),3:(160,138,110),4:(150,146,146),5:(236,240,244)}
UP=.85; PITCH=math.radians(50); S3=math.sqrt(3)
def cen(c,r): return (1.5*c, S3*(r+(c&1)/2))
def nb(c,r):
    o=[(0,-1),(0,1),(1,-1),(1,0),(-1,-1),(-1,0)] if not c&1 else [(0,-1),(0,1),(1,0),(1,1),(-1,0),(-1,1)]
    return [(c+a,r+b) for a,b in o]
def dist(a,b):
    def cu(c,r): z=r-(c-(c&1))//2; return c,z,-c-z
    return max(abs(x-y) for x,y in zip(cu(*a),cu(*b)))
def path(H,a,b,maxstep=1,block=()):
    """cheapest walk: steps over maxstep are cliffs; up costs more, down less; depth -2 is deep water"""
    D={a:0};P={};q=[(0,a)]
    while q:
        d,u=heapq.heappop(q)
        if u==b: break
        if d>D[u]: continue
        for v in nb(*u):
            if v not in H or v in block or H[v]<=-2: continue
            s=H[v]-H[u]
            if abs(s)>maxstep: continue
            n=d+1+(1.2*s if s>0 else .0)+(1 if H[v]==-1 else 0)
            if n<D.get(v,9e9): D[v]=n;P[v]=u;heapq.heappush(q,(n,v))
    if b not in D: return []
    r=[b]
    while r[-1]!=a: r.append(P[r[-1]])
    return r[::-1]
def reach(H,t,base):
    """+1 hex of range per level above the target; ground higher than the straight line of fire blocks it"""
    out=set()
    for v in H:
        d=dist(t,v)
        if d==0 or d>base+max(0,H[t]-H[v]): continue
        (x0,y0),(x1,y1)=cen(*t),cen(*v); ok=True
        for i in range(1,d*4):
            f=i/(d*4); x,y=x0+(x1-x0)*f,y0+(y1-y0)*f
            u=min(H,key=lambda k:(cen(*k)[0]-x)**2+(cen(*k)[1]-y)**2)
            if u not in(t,v) and H[u]>H[t]+1+(H[v]+.6-H[t]-1)*f+.05: ok=False;break
        if ok: out.add(v)
    return out
def draw(H,name,over={},W=2048,Ht=1152,marks={},dots=None,on=None,R=17):
    sy,sz=math.sin(PITCH),math.cos(PITCH)
    def pr(x,y,h): return (x, y*sy-h*UP*sz*1.25)
    pts=[pr(cen(*k)[0]+math.cos(a)*1,cen(*k)[1]+math.sin(a),h) for k in H for a in (0,1.57,3.14,4.71) for h in(-3,H[k])]
    x0=min(p[0] for p in pts);x1=max(p[0] for p in pts);y0=min(p[1] for p in pts);y1=max(p[1] for p in pts)
    s=min(W*.96/(x1-x0),Ht*.94/(y1-y0)); ox=(W-s*(x0+x1))/2; oy=(Ht-s*(y0+y1))/2
    P=lambda x,y,h:(lambda p:(p[0]*s+ox,p[1]*s+oy))(pr(x,y,h))
    if on:   # put enemy dots on a painted picture that keeps this framing
        im=Image.open(on).convert("RGB"); f=im.width/W; d=ImageDraw.Draw(im)
        for a,b in zip(dots,dots[1:]):
            for t in (0,.5):
                x,y=[u+(v-u)*t for u,v in zip(cen(*a),cen(*b))]; h=H[a] if t<.5 else max(H[a],H[b])
                X,Y=P(x,y,h); d.ellipse([X*f-R,Y*f-R,X*f+R,Y*f+R],fill=(255,0,40),outline=(255,255,255),width=3)
        im.save(os.path.join(OUT,name+".jpg"),quality=92); return
    im=Image.new("RGB",(W,Ht),(205,205,210)); d=ImageDraw.Draw(im)
    for k in sorted(H,key=lambda k:cen(*k)[1]):
        x,y=cen(*k);h=H[k];c=over.get(k,COL[h])
        co=[(x+math.cos(math.radians(60*i)),y+math.sin(math.radians(60*i))) for i in range(6)]
        side=COL[h] if h>=0 else (110,96,80)
        for i,sh in((0,.62),(1,.75),(2,.5)):
            a,b=co[i],co[(i+1)%6]
            d.polygon([P(*a,h),P(*b,h),P(*b,-3),P(*a,-3)],fill=tuple(int(v*sh) for v in side))
            for l in range(-2,h): d.line([P(*a,l),P(*b,l)],fill=tuple(int(v*sh*.75) for v in side),width=2)
        d.polygon([P(*p,h) for p in co],fill=c,outline=(50,50,50)); 
        if k in marks:
            m=marks[k];hh=2.6
            d.polygon([P(x-.45,y,h),P(x+.45,y,h),P(x+.35,y,h+hh),P(x-.35,y,h+hh)],fill=m,outline=(0,0,0))
    im.save(os.path.join(OUT,name+".png"))
def bump(c,r,cc,cr,a,w):
    (x,y),(u,v)=cen(c,r),cen(cc,cr); return a*math.exp(-((x-u)**2+(y-v)**2)/(w*w))
NC,NR=17,10
RIVER=[(9,-1),(8,2),(9,4),(12,6),(12,10)]
def seg(p,a,b):
    (x,y),(ax,ay),(bx,by)=p,a,b;t=max(0,min(1,((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2)));return math.hypot(x-ax-t*(bx-ax),y-ay-t*(by-ay))
def main_map():
    H={}
    for c in range(NC):
        for r in range(NR):
            h=.2+bump(c,r,5,2,5.4,3.0)+bump(c,r,13,3,4.4,2.6)+bump(c,r,1,7,2.4,2.8)+bump(c,r,8,8,3.6,2.3)+bump(c,r,16,8,3.2,2.6)+bump(c,r,0,1,1.6,2.5)
            H[c,r]=max(0,min(5,round(h)))
            d=min(seg(cen(c,r),cen(*a),cen(*b)) for a,b in zip(RIVER,RIVER[1:]))
            if d<.95: H[c,r]=-2
            elif d<1.9: H[c,r]=min(H[c,r],-1) if (c+r)%3 else min(H[c,r],0)
    for k in [(9,5),(10,5),(10,4)]:            # the ford
        if k in H: H[k]=-1
    return H
if __name__=="__main__":
    H=main_map(); G,E=(1,7),(16,1)
    H[E]=min(H[E],1)
    p=path(H,E,G); print("route",len(p),[(k,H[k]) for k in p])
    for r in range(NR): print(" ".join("%2d"%H[c,r] for c in range(NC)))
    draw(H,"gb_map",{k:(226,196,140) for k in p})

    # terrain rule 1: the one buildable raise (+2) that lengthens the route most
    best=(0,None,None)
    for k in p[2:-2]:
        J=dict(H); J[k]+=2; q=path(J,E,G)
        if q and len(q)>best[0]: best=(len(q),k,q)
    n,k,q=best; J=dict(H); J[k]+=2; print("raise",k,"route",len(p),"->",n)
    T=(226,196,140); draw(J,"gb_raised",{**{x:T for x in q},k:(230,70,60)})
    # terrain rule 2: the same tower (base range 2) on the peak and in the valley
    hi,lo=(5,2),(5,5); Y=(250,214,70)
    a,b=reach(H,hi,2),reach(H,lo,2); print("reach: peak",len(a),"valley",len(b))
    draw(H,"gb_range_high",{x:Y for x in a},marks={hi:(40,90,220)}); draw(H,"gb_range_low",{x:Y for x in b},marks={lo:(40,90,220)})

    # the eight heights as a staircase
    draw({(2*c,0):c-2 for c in range(8)},"gb_steps",W=2048,Ht=1152)
    if os.path.exists(OUT+"/build.jpg"): draw(H,"marked",dots=p[:-3],on=OUT+"/build.jpg")
