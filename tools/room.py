"""How much room a valley gives: python tools/room.py [game/scripts/valley.gd]   (valley.py uses the same functions)"""
import re,sys,heapq,random
def load(p):
    s=open(p,encoding="utf-8").read()
    rows=eval(re.search(r"const ROWS := (\[.*?\]\])",s,re.S).group(1))
    vec=lambda n:[tuple(map(int,x)) for x in re.findall(r"Vector2i\((\d+), (\d+)\)",re.search(r"const %s := (.*)"%n,s).group(1))]
    f={n:vec(n) for n in("CASTLE","GATE","SPAWN","FOREST","CRYSTAL","MARSHAL","ROCKS")}
    for n in("BRIDGE","ICE","TARN","POOL","KINGS","MOOR"): f[n]=vec(n) if "const %s := "%n in s else []
    u=re.search(r"const UNDER := (.*)",s); f["UNDER"]={(int(a),int(b)):int(l) for a,b,l in re.findall(r"Vector2i\((\d+), (\d+)\): (-?\d+)",u.group(1))} if u else {}
    global LIKED; LIKED=set(vec("HIGH_ROAD")) if "const HIGH_ROAD := " in s else set()
    return rows,f
def nxt(v,d):
    c,r=v;o=c&1
    return [(c,r-1),(c+1,r-1+o),(c+1,r+o),(c,r+1),(c-1,r+o),(c-1,r-1+o)][d]
def ring(v): return [nxt(v,d) for d in range(6)]
LIKED=set()          # HIGH_ROAD of valley.gd: cells the walkers prefer when two ways are equally long
def path(h,b,a,z,climb=1,floats=False,under={}):
    """The way the game's walkers take (same costs as world.gd); [] if there is none. under: the ground below bridge cells; one may walk over a bridge and under it (there a cell counts as (column, row, 1))."""
    lv=lambda n:under[n[:2]] if len(n)>2 else h[n]
    D={a:0};P={};q=[(0,a)]
    while q:
        c,u=heapq.heappop(q)
        if u==z: break
        if c>D[u]: continue
        for d in range(6):
            v=nxt(u[:2],d)
            if v not in h or (v in b and v!=z): continue
            if v in under and abs(under[v]-lv(u))<abs(h[v]-lv(u)): v=(*v,1)
            if lv(v)<=-2 and not floats: continue
            s=max(lv(v),-1)-max(lv(u),-1)
            if abs(s)>climb: continue
            n=c+1+(1.2*s if s>0 else 0)+(0 if floats or lv(v)>=0 else 1)+.001*d+(0 if v[:2] in LIKED else .008)
            if n<D.get(v,1e9): D[v]=n;P[v]=u;heapq.heappush(q,(n,v))
    if z not in D: return []
    o=[z]
    while o[-1]!=a: o.append(P[o[-1]])
    return [v[:2] for v in o[::-1]]
def walls(f):          # nobody walks or builds there
    return set(f["FOREST"]+f["CRYSTAL"]+f["MARSHAL"]+f["ROCKS"]+f["CASTLE"]+ring(f["CASTLE"][0])+f.get("ICE",[])+f.get("TARN",[])+f.get("POOL",[])+[u for k in f.get("KINGS",[]) for u in [k]+ring(k)])
def pack(cs,tries=40):          # how many fit side by side: the best of many orders
    best=[];rnd=random.Random(1)
    for k in range(tries):
        used=set();n=[]
        for c in (cs if k==0 else rnd.sample(cs,len(cs))):
            if not used&set(c): used|=set(c);n.append(c)
        if len(n)>len(best): best=n
    return best
def measure(rows,f):
    h={(c,r):x for r,row in enumerate(rows) for c,x in enumerate(row)}; b=walls(f)
    road=[path(h,b,s,f["GATE"][0],under=f.get("UNDER",{})) for s in f["SPAWN"]]; on={v for p in road for v in p}
    free={v for v in h if h[v]>=0 and v not in b and v not in on and v not in f["SPAWN"]+f["GATE"]+f.get("BRIDGE",[])}
    near={u for v in on for u in ring(v)+[w for x in ring(v) for w in ring(x)]}&free
    flat=lambda c:all(x in free for x in c) and len({h[x] for x in c})==1
    tri=[t for v in sorted(free) for t in ((v,nxt(v,1),nxt(v,2)),(v,nxt(v,2),nxt(v,3))) if flat(t)]
    sev=[tuple([v]+ring(v)) for v in sorted(free) if flat([v]+ring(v))]
    seen=set();areas=[]
    for v in free:
        if v in seen: continue
        st=[v];seen.add(v);k=0
        while st:
            u=st.pop();k+=1
            for w in ring(u):
                if w in free and w not in seen and h[w]==h[u]: seen.add(w);st.append(w)
        areas.append((k,h[v]))
    areas.sort(reverse=True); land=[v for v in h if h[v]>=0]; wide={v for t in tri for v in t}
    by=lambda cs:[c for c in cs if set(c)&near]
    return dict(h=h,b=b,road=road,on=on,free=free,near=near,tri=pack(tri),tri_near=pack(by(tri)),sev=pack(sev),sev_near=pack(by(sev)),sev_all=sev,areas=areas,land=land,wide=wide)
def report(m):
    L=len(m["land"]);h=m["h"];n4=sum(h[v]<5 for v in m["free"])
    return "\n".join([
        f"cells {len(h)}, land {L}, free land {len(m['free'])} ({100*len(m['free'])//L}% of land; {100*len(m['wide'])//L}% free AND level with a free pair beside it), below crag height {n4}, within 2 of a road {len(m['near'])}",
        f"road lengths {[len(p) for p in m['road']]}",
        f"3-hex sites side by side {len(m['tri'])} (within 2 of a road {len(m['tri_near'])})   7-hex sites fit at once {len(m['sev'])} (near a road {len(m['sev_near'])}), places to centre one {len(m['sev_all'])}",
        f"of these below level 9: 3-hex {sum(h[c[0]]<9 for c in m['tri'])}, 7-hex {sum(h[c[0]]<9 for c in m['sev'])}",
        f"flat areas (size, level) {m['areas'][:14]} singles {sum(a[0]==1 for a in m['areas'])}",
        "cells by level "+str({l:sum(x==l for x in h.values()) for l in range(-2,17)})])
if __name__=="__main__": print(report(measure(*load(sys.argv[1] if len(sys.argv)>1 else "game/scripts/valley.gd"))))
