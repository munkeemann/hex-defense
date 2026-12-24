import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
reset()
base = lathe([(.62,0),(.55,.12),(.5,.2),(.44,1.3),(.52,1.42),(.55,1.6)], color="stone", sides=10, bevel=.02)
vary(base,.05); fade(base,"stone_dark",amount=.35)
cren = ring(box((.16,.22,.2), color="marble", bevel=.02), 8, .47); cren=[place(c,(0,0,1.58)) for c in cren]
body = join([base,*cren], "Body")
head = join([box((.16,.7,.1),(0,.1,1.72),"wood"), tube([(-.4,.3,1.8),(0,.42,1.78),(.4,.3,1.8)],[.02,.04,.02],"royal")], "Head"); pivot(head,(0,0,1.7)); parent(head, body)
w = box((.1,.03,.2),(0,.5,.8),kind="glow_window",bevel=0,name="Win"); parent(w, body)
clip("fire", .5, {head: {"rot":[(0,(0,0,0)),(.1,(-12,0,0)),(.5,(0,0,0))]}})
shade_all(); shot("sample"); pose("fire",.1); shot("sample_fire", yaw=30); pose(None); export("towers","_sample")
