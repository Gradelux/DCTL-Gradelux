import sys
from ll import *
import numpy as np
from PIL import Image
a,w,h=load('night_1920x1080')
pts=[(int(0.62*w),int(0.8*h)),(int(0.35*w),int(0.3*h)),(int(0.5*w),int(0.5*h)),(int(0.2*w),int(0.3*h))]
ims=[]
for sp in sys.argv[1].split(";"):
  p=dict(kv.split("=") for kv in sp.split(","))
  _,o,i=run('night_1920x1080',**p); print(p,i)
  row=[]
  for (x,y) in pts:
    c=np.clip(o[:,y-60:y+60,x-60:x+60].transpose(1,2,0),0,1); row.append((c*255).astype(np.uint8))
  ims.append(np.concatenate(row,1))
Image.fromarray(np.concatenate(ims,0)).resize((360*4*3//3*1,0) if False else (1200, 300*len(ims)),Image.NEAREST).save(SP+'/petal.png')
