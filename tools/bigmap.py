"""The 24-segment endgame map: grows from the round 3 valley. Writes concept/round3/gb_big*.png and routes."""
import random, math, os, json, sys
import greybox as g
SW,SH=16,10
SEG=[(sx,sy) for sy in range(5) for sx in range(6) if (sx,sy) not in {(0,0),(5,0),(0,4),(5,4),(4,4),(0,3)}]   # 24 segments
HOME=(2,2)
def build():
    R=random.Random(11); hills=[]
    for sx,sy in SEG:
        for _ in range(3): hills.append((sx*SW+R.randint(1,15),sy*SH+R.randint(1,9),R.uniform(2.4,6),R.uniform(2.0,3.8)))
    ox,oy=HOME[0]*SW,HOME[1]*SH
    rivers=[[(44,-1),(38,8),(46,14)]+[(c+ox,r+oy) for c,r in g.RIVER]+[(40,36),(50,42),(47,51)],[(97,18),(84,20),(78,27),(70,30),(66,38),(52,40)]]
    home=g.main_map(); H={}
    for sx,sy in SEG:
        for c in range(sx*SW,sx*SW+SW):
            for r in range(sy*SH,sy*SH+SH):
                if (sx,sy)==HOME: H[c,r]=home[c-ox,r-oy]; continue
                x,y=g.cen(c,r); h=.1+sum(g.bump(c,r,a,b,i,w) for a,b,i,w in hills if abs(a-c)<12 and abs(b-r)<12)
                H[c,r]=max(0,min(5,round(h)))
                d=min(g.seg((x,y),g.cen(*a),g.cen(*b)) for v in rivers for a,b in zip(v,v[1:]))
                if d<1.3: H[c,r]=-2
                elif d<2.6: H[c,r]=-1
                if -2==H[c,r] and (c%19 in(3,4) or r%13 in (5,6)): H[c,r]=-1      # fords
    G=(ox+1,oy+7)
    for k in H:                                   # the city stands on a wide low terrace
        d=g.dist(k,G)
        if d<=3: H[k]=2
        elif d<=5 and H[k]>=0: H[k]=min(max(H[k],1 if d==4 else 0),3)
    return H,G
if __name__=="__main__":
    H,G=build(); print("hexes",len(H),"segments",len(SEG))
    routes=[]
    for e in [(95,14),(70,1),(18,3),(1,16),(20,47),(94,36),(60,48)]:
        e=min(H,key=lambda k:g.dist(k,e)); H[e]=0 if H[e]>1 else H[e]; p=g.path(H,e,G)
        print(e,len(p)); 
        if p: routes.append(p)
    T=(226,196,140); road={k:T for p in routes for k in p}
    g.draw(H,"gb_big",{**road,**{k:(40,80,255) for k in H if g.dist(k,G)<=3}},W=2752,Ht=1536)
    def tint(segs,name):
        S={(c,r):v for (c,r),v in H.items() if (c//SW,r//SH) in segs}
        ov={}
        for k,v in S.items():
            b=road.get(k,g.COL[v]); f=1.12 if (k[0]//SW+k[1]//SH)%2 else .88
            ov[k]=tuple(min(255,int(q*f)) for q in b)
        lim=[(c,r) for c in(0,95) for r in(0,49)]
        g.draw(S,name,ov,W=1500,Ht=838)
    o=sorted(SEG,key=lambda s:(abs(s[0]-HOME[0])+abs(s[1]-HOME[1]),s!=(3,2)))
    tint(set(o[:1]),"gb_grow1"); tint(set(o[:8]),"gb_grow8"); tint(set(o),"gb_grow24")
    if len(sys.argv)>1:
        seen=set()
        for i,p in enumerate(routes): g.draw(H,"marked_big",W=2752,Ht=1536,dots=p[:-5],on=g.OUT+("/big_day.jpg" if i==0 else "/marked_big.jpg"),R=9)
