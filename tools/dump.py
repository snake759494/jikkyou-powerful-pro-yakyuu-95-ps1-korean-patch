import sys;sys.path.insert(0,'tools')
from res import *
import numpy as np
from PIL import Image,ImageDraw
def idx(b,w,h,bpp=4):
    a=np.frombuffer(b[:w*h*2].ljust(w*h*2,b'\0'),np.uint8).reshape(h,w*2)
    return np.stack([a&15,a>>4],-1).reshape(h,w*4) if bpp==4 else a
if __name__=='__main__':
  for n in ('EXE','D1','D2','D3'):
    d=data(n);b=base(n);L=[];seen={}
    for e in ents(n):
        o,t,k,x,y,w,h,z,p=e
        if h==1 or not 0<=p-b<len(d): continue
        if t==10:
            try: r,_=dec(d,p-b)
            except Exception as E: print('bad',n,hex(o),e);continue
            if len(r)!=w*h*2: print('size',n,hex(p),len(r),w,h)
        else: r=d[p-b:p-b+w*h*2]
        if p in seen: continue
        seen[p]=1;L.append((hex(p)[4:],x,y,w,h,r))
    print(n,len(L))
    for pg in range(0,len(L),12):
        S=Image.new('L',(4*260,3*276));D_=ImageDraw.Draw(S)
        for i,(p,x,y,w,h,r) in enumerate(L[pg:pg+12]):
            im=Image.fromarray((idx(r,w,h)*17).astype(np.uint8)).crop((0,0,256,256));S.paste(im,(i%4*260,i//4*276+12));D_.text((i%4*260,i//4*276),'%s %d,%d %dx%d'%(p,x,y,w,h),fill=255)
        S.save('work/v/%s_%d.png'%(n,pg//12))
