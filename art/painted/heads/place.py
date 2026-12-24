"""The five enemy portraits, from Gemini's paintings (*.jpg here, what was asked for: prompts/) to art/painted/head_*.png and crest_*.png:   python art/painted/heads/place.py [goblin ...]   then   python art/ui.py --bake --only=foe_*
It cuts them out (art/cut.py) and lays them where the raw renders stand. The numbers are in place.json: S = side of the painting in the 320 picture, (u,v) the point of the painting that goes to (x,y); all other points are parts of the painting too.
"touch" puts single places right, each inside a soft outline (poly, soft): only = yellow | dark | red | not_red (which colours there), grey = how far toward cold grey, hue = the colour it goes to and how far, gain = brighter or darker, rim = a light edge along the upper left"""
import sys, os; HERE=os.path.dirname(os.path.abspath(__file__)); PAINT=os.path.dirname(HERE); sys.path.insert(0,os.path.dirname(PAINT)); import cut, json, numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
def touch(i,t):
    a=np.asarray(i).astype(np.float32); c=a[...,:3]; al=a[...,3]; m=Image.new("L",i.size,0); ImageDraw.Draw(m).polygon([(u*i.width,v*i.height) for u,v in t["poly"]],fill=255); w=np.asarray(m.filter(ImageFilter.GaussianBlur(t.get("soft",.015)*i.width))).astype(np.float32)/255
    r,g,b=c[...,0],c[...,1],c[...,2]; mx=c.max(2); mn=c.min(2); red=np.clip((r-np.maximum(g,b)-28)/30,0,1)
    if t.get("only")=="yellow": w=w*np.clip((r-g+14)/22,0,1)*np.clip((np.minimum(r,g)-b-8)/30,0,1)          # ochre, not the green beside it
    if t.get("only")=="red": w=w*red
    if t.get("only")=="not_red": w=w*(1-red)
    if t.get("only")=="dark": w=w*(1-red)*np.clip((165-mn)/60,0,1)
    w=w[...,None]; l=c.mean(2,keepdims=True); n=c
    if "grey" in t: n=n+(l*np.array([.93,.94,1.05])-n)*t["grey"]
    if "hue" in t: h=np.array(t["hue"][0],np.float32); n=n+(l*h/h.mean()-n)*t["hue"][1]
    n=n*t.get("gain",1)+t.get("add",0)
    if "rim" in t:          # where the figure ends a few points further up and to the left
        d=max(1,round(t["rim"][1]*i.width)); e=np.zeros_like(al); e[d:,d:]=al[:-d,:-d]; k=np.asarray(Image.fromarray((np.clip(al-e,0,255)).astype("uint8")).filter(ImageFilter.GaussianBlur(d*.45))).astype(np.float32)/255; n=n+(np.array(t["rim"][0],np.float32)-n)*np.clip(k*1.2,0,1)[...,None]*t["rim"][2]
    return Image.fromarray((np.dstack([c+(n-c)*w,al])+.5).clip(0,255).astype("uint8"),"RGBA")
def bil(m,y,x):
    y0=np.floor(y).astype(int); x0=np.floor(x).astype(int); fy=y-y0; fx=x-x0; g=lambda Y,X: np.where((Y>=0)&(Y<m.shape[0])&(X>=0)&(X<m.shape[1]),m[Y.clip(0,m.shape[0]-1),X.clip(0,m.shape[1]-1)],0)
    return g(y0,x0)*(1-fy)*(1-fx)+g(y0,x0+1)*(1-fy)*fx+g(y0+1,x0)*fy*(1-fx)+g(y0+1,x0+1)*fy*fx
R=2                                    # twice the raw size: the bake shrinks it anyway
P=json.load(open(os.path.join(HERE,"place.json"))); only=sys.argv[1:]
for n,p in P.items():
    if only and n not in only: continue
    i=cut.cut(os.path.join(HERE,p.get("src",n)+".jpg"), round(p["S"]*R))
    a=np.asarray(i).astype(np.float32).copy(); c=a[...,:3]/255; g=p.get("gamma",1); c=np.clip(c,0,1)**g; l=c.mean(2,keepdims=True); c=l+(c-l)*p.get("sat",1); c=(c-.5)*p.get("con",1)+.5+p.get("add",0); c*=np.array(p.get("tint",[1,1,1])); a[...,:3]=np.clip(c,0,1)*255; i=Image.fromarray((a+.5).clip(0,255).astype("uint8"),"RGBA")
    if "cool" in p:          # warm light on grey fur back toward grey: only orange and brown, not the red mouth
        a=np.asarray(i).astype(np.float32); c=a[...,:3]; mx=c.max(2); mn=c.min(2); hue=(c[...,1]-mn)/np.maximum(mx-mn,1); w=((c[...,0]>=c[...,1])&(c[...,1]>=c[...,2]))*np.clip((hue-.18)/.15,0,1)*p["cool"]; l=c.mean(2); c=c*(1-w[...,None])+np.dstack([l*.97,l*.99,l*1.08])*w[...,None]; a=np.dstack([c,a[...,3]]); i=Image.fromarray((a+.5).clip(0,255).astype("uint8"),"RGBA")
    if "red" in p:           # the plume: stronger red
        a=np.asarray(i).astype(np.float32); c=a[...,:3]; w=np.clip((c[...,0]-np.maximum(c[...,1],c[...,2])-55)/40,0,1)*(np.arange(i.height)[:,None]<p["red"][1]*i.height); f=1+(p["red"][0]-1)*w; c=np.dstack([255*(c[...,0]/255)**(1/f),c[...,1]*(1-.12*w),c[...,2]*(1-.35*w)]); a=np.dstack([c,a[...,3]]); i=Image.fromarray((a+.5).clip(0,255).astype("uint8"),"RGBA")
    for t in p.get("touch",[]): i=touch(i,t)
    if "press" in p:         # everything above a line (v) is pressed down to k of its height: shorter points on the crown, so the skull can be larger
        y=round(p["press"][0]*i.height); h=round(y*p["press"][1]); q=Image.new("RGBA",i.size,0); q.paste(i.crop((0,y,i.width,i.height)),(0,y)); q.paste(i.resize((i.width,h),Image.LANCZOS,(0,0,i.width,y)),(0,y-h)); i=q
    pad=0
    if "grow" in p:          # what stands on the skull grows from its root (u0, root) upward
        u0,root,k=p["grow"]; pad=round(i.height*.2); q=Image.new("RGBA",(i.width,i.height+pad),0); q.paste(i,(0,pad)); a=np.asarray(q).astype(np.float32)/255; a=a.copy(); a[...,:3]*=a[...,3:]; H,W=a.shape[:2]; r=pad+root*i.height; d=np.maximum(r-np.arange(H),0); t=np.clip(d/(.07*i.height),0,1); s_=1+(k-1)*t*t*(3-2*t); src=np.zeros(H); acc=0
        for y in range(int(r),-1,-1): acc+=1/s_[y]; src[y]=r-acc
        yy=np.where(np.arange(H)<=int(r),src,np.arange(H)); X=np.arange(W)[None,:]; xx=u0*W+(X-u0*W)/s_[:,None]; Y=np.repeat(yy[:,None],W,1)
        b=np.dstack([bil(a[...,j],Y,xx) for j in range(4)]); b[...,:3]=np.where(b[...,3:]>.002,b[...,:3]/np.maximum(b[...,3:],.002),0); i0h=i.height; i=Image.fromarray((b*255+.5).clip(0,255).astype("uint8"),"RGBA")
    if p.get("turn"): i=i.rotate(p["turn"],Image.BICUBIC,center=(p["uv"][0]*i.width,p["uv"][1]*(i.height-pad)+pad))
    o=Image.new("RGBA",(320*R,320*R),0); at=(round(p["xy"][0]*R-p["uv"][0]*i.width),round(p["xy"][1]*R-p["uv"][1]*(i.height-pad)-pad)); big=Image.new("RGBA",(1600,1600),0); big.alpha_composite(i,(480+at[0],480+at[1])); o=big.crop((480,480,480+320*R,480+320*R)); o.save(os.path.join(PAINT,"head_%s.png"%n))
    if "crest" in p:
        m=Image.new("L",o.size,0); ImageDraw.Draw(m).polygon([(at[0]+u*i.width,at[1]+pad+v*(i.height-pad)) for u,v in p["crest"]],fill=255); m=m.filter(ImageFilter.GaussianBlur(p.get("soft",1.2)*R)); q=o.copy(); q.putalpha(ImageChops.multiply(o.getchannel("A"),m)); q.save(os.path.join(PAINT,"crest_%s.png"%n))
