"""The wide picture: hero_a.jpg is the finished painting, hero_b.jpg the same with more calm room at the left, painted by Gemini round it. Where both have the same thing the first one is kept (its faces are the better ones).   python art/painted/steam/join.py hero_a.jpg hero_b.jpg hero.jpg"""
import sys, numpy as np
from PIL import Image, ImageFilter
a=Image.open(sys.argv[1]).convert("RGB"); b=Image.open(sys.argv[2]).convert("RGB"); W,H=b.size
pad=round(3168*.12)/3168*W; w=W-pad; h=w*a.height/a.width; y0=int(1344*.06)/1344*H
def shot(dx=0,dy=0,k=1.0): s=a.resize((round(w*k),round(h*k)),Image.LANCZOS); o=b.copy(); o.paste(s,(round(pad+dx),round(y0+dy))); return o
# how far has the second painting slipped? compared on a small grey copy, then finely
g=lambda i,n: np.asarray(i.convert("L").resize((W//n,H//n),Image.BOX)).astype(np.float32)
B=g(b,4); A=g(shot(),4); y1,y2,x1,x2=H//4*2//10,H//4*8//10,W//4*3//10,W//4*94//100; best=None
for dy in range(-8,9):
    for dx in range(-8,9):
        e=np.abs(A[y1:y2,x1:x2]-B[y1+dy:y2+dy,x1+dx:x2+dx]).mean(); best=min(best or (1e9,),(e,dx*4,dy*4))
print("slipped by",best)
o=shot(best[1],best[2]); m=Image.new("L",(W,H),0); f=int(W*.012); m.paste(255,(round(pad+best[1]+2.5*f),round(y0+best[2]+2*f),W,round(y0+best[2]+h-2*f))); m=m.filter(ImageFilter.GaussianBlur(f)); mm=np.asarray(m).copy(); mm[:,W-3*f:]=mm[:,W-3*f-1:W-3*f]
Image.composite(o,b,Image.fromarray(mm)).save(sys.argv[3],quality=95)
