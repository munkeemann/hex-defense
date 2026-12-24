"""The rough collage for the cover: the Marshal of an earlier painting closer up, the enemies' painted heads set round him. Gemini then paints bodies, light and mist (prompts/capsule4.txt).   python art/painted/steam/collage.py capsule2.jpg out.jpg
Given the collage AND the earlier painting it only copies the earlier painting; so it gets the collage alone."""
import sys; sys.path.insert(0,"art")
from PIL import Image, ImageFilter, ImageOps, ImageEnhance
import cut
W,H=1696,2528; k=W/1568
c=Image.open(sys.argv[1]).convert("RGB")
x0,x1,y0=80,1430,40; s=1568/(x1-x0)
C=c.crop([round(v*k) for v in (x0,y0,x1,y0+2337/s)]).resize((W,H),Image.LANCZOS)
def dark(box,blur,alpha,col):
    global C
    m=Image.new("L",(W,H),0); m.paste(alpha,[round(v*k) for v in box]); m=m.filter(ImageFilter.GaussianBlur(blur)); C=Image.composite(Image.new("RGB",(W,H),col),C,m)
dark((1000,1330,1700,2400),60,255,(16,26,58)); dark((-200,1620,1700,2500),70,255,(8,14,34)); dark((1400,1060,1700,1700),70,235,(120,22,26))
def head(f,g,w,cx,cy,flip,b=1.0):
    i=cut.cut("art/painted/heads/%s.jpg"%f,0,None,g); i=i.crop(i.getbbox()); i=ImageOps.mirror(i) if flip else i; i=i.resize((round(w*k),round(w*k*i.height/i.width)),Image.LANCZOS)
    if b!=1: a=i.getchannel("A"); i=ImageEnhance.Brightness(i.convert("RGB")).enhance(b).convert("RGBA"); i.putalpha(a)
    C.paste(i,(round(cx*k-i.width/2),round(cy*k-i.height/2)),i)
head("troll2","green",560,1275,1270,True); head("orc2","magenta",420,270,1540,False); head("goblin2","magenta",470,1130,1690,True,.92); head("goblin2","magenta",400,650,1735,False,.72)
dark((-200,1870,1700,2500),45,250,(8,14,34)); C.save(sys.argv[2],quality=93)
