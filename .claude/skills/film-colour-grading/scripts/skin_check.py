import numpy as np, colorsys, sys
from PIL import Image
def stats(f, box):
    x=np.asarray(Image.open(f).convert('RGB'),dtype=float)/255; H,W=x.shape[:2]
    r=x[int(box[1]*H):int(box[3]*H), int(box[0]*W):int(box[2]*W)].reshape(-1,3)
    l=r@[.2126,.7152,.0722]; r=r[(l>0.2)&(l<0.97)]; m=r.mean(0); h,s,v=colorsys.rgb_to_hsv(*m)
    Y=m@[.2126,.7152,.0722]; ang=np.degrees(np.arctan2((m[0]-Y)/1.5748,(m[2]-Y)/1.8556))%360
    C=np.hypot((m[0]-Y)/1.5748,(m[2]-Y)/1.8556)
    return f"{ang:5.1f}° chroma {C:.3f} luma {Y:.2f}"
boxes=[("Face L",(0.285,0.365,0.33,0.40)),("Face R",(0.705,0.37,0.75,0.39)),("Jaw/neck L",(0.29,0.395,0.325,0.42)),("Arm R",(0.60,0.44,0.66,0.47))]
for n,b in boxes: print(f"{n:11}", " | ".join(f"{f.split('.')[0]}: {stats(f,b)}" for f in sys.argv[1:]))
