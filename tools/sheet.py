import sys
from PIL import Image
out,w,cols,*fs=sys.argv[1:]; w=int(w);cols=int(cols)
ims=[Image.open(f) for f in fs]; ims=[i.resize((w,i.height*w//i.width)) for i in ims]
hs=[max(i.height for i in ims[k:k+cols]) for k in range(0,len(ims),cols)]
s=Image.new("RGB",(w*cols,sum(hs)))
for k,i in enumerate(ims): s.paste(i,(w*(k%cols),sum(hs[:k//cols])))
s.save(out,quality=85)
