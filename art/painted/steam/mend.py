"""Mends the wide picture after join.py: two corners were painted anew by Gemini (prompts/hero_axe.txt: an arm with an axe that belonged to nobody; prompts/hero_goblins.txt: a goblin without his cap and with a third foot, and the double lines round the boots of the large one). Only the mended places are taken, with soft edges.   python art/painted/steam/mend.py hero.jpg hero.jpg"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); h=Image.open(sys.argv[1]).convert("RGB")
def lay(name,x,y,n,places,soft):
    """name: the corner painted anew, x y n: where and how large it was cut out, places: polygons in points of that corner"""
    old=h.crop((x,y,x+n,y+n)); new=Image.open(os.path.join(HERE,name)).convert("RGB").resize((n,n),Image.LANCZOS); m=Image.new("L",(n,n),0); d=ImageDraw.Draw(m)
    for p in places: d.polygon(p,fill=255)
    m=m.filter(ImageFilter.GaussianBlur(soft)); a=np.asarray(old).astype(np.float32); b=np.asarray(new).astype(np.float32); g=lambda q: q.mean(-1); best=None; e=40; far=np.asarray(m)[e:-e,e:-e]<3
    for dy in range(-5,6):
        for dx in range(-5,6): v=np.abs(g(a)[e:-e,e:-e]-g(b)[e+dy:n-e+dy,e+dx:n-e+dx])[far].mean(); best=min(best or (1e9,),(v,dx,dy))
    print(name,"differs by %.1f, slipped by %d %d"%best); s=Image.new("RGB",(n,n)); s.paste(new,(0,0)); s.paste(new,(-best[1],-best[2])); h.paste(Image.composite(s,old,m),(x,y))
lay("hero_axe.jpg",1800,900,900,[[(222,118),(440,118),(436,330),(418,362),(385,366),(362,400),(362,470),(384,640),(396,672),(345,640),(318,560),(300,470),(296,330),(262,262),(222,240)]],5)
lay("hero_goblins.jpg",5200,1552,1136,[[(330,205),(480,205),(500,268),(470,300),(350,300),(332,268)],[(262,470),(345,470),(345,600),(262,600)],[(690,690),(1136,690),(1136,1136),(690,1136)]],7)
h.save(sys.argv[2],quality=95)
