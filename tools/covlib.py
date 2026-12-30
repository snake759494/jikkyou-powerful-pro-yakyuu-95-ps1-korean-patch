"""에뮬 프로세스 안에서 도는 검사: 고친 글자 칸이 실제로 그려졌는지"""
import numpy as np,pickle,ctypes as C
R=pickle.load(open('work/cov.pkl','rb'))   # (id, bpp, vx(워드), vy, 색인배열 h×w, x,y)
def vram(core):
    sz=core.retro_serialize_size();b=C.create_string_buffer(sz);core.retro_serialize(b,sz);d=b.raw;j=d.find(b'GPURAM[0][0]')+16
    return np.frombuffer(d[j:j+1048576],'<u2').reshape(512,1024)
def crop(v,bpp,vx,vy,x,y,w,h):
    k=16//bpp;x0=vx*k+x;a=v[(vy+y)%512:(vy+y)%512+h];X=np.arange(x0,x0+w);return (a[:,(X//k)%1024]>>((X%k)*bpp))&((1<<bpp)-1)
def prims(r):
    W=np.frombuffer(r,'<u4');c=(W>>24).astype(np.uint8);S=set();c1=np.roll(c,1);c2=np.roll(c,2);c3=np.roll(c,3)
    for i in np.where((c>=0x2c)&(c<=0x2f)&(c1==9))[0]:
        if i<1 or i+8>=len(W) or W[i-1]>>24!=9: continue
        w=[int(q) for q in W[i:i+9]];us=[w[k]&255 for k in(2,4,6,8)];vs=[w[k]>>8&255 for k in(2,4,6,8)];tp=w[4]>>16
        S.add(((tp&15)*64,(tp>>4&1)*256,4<<(tp>>7&3),min(us),min(vs),max(us)-min(us),max(vs)-min(vs)))
    for i in np.where((c>=0x64)&(c<=0x7f)&((c&4)>0)&(((c1==0xe1)&(c2>=4)&(c2<=6))|((c2==0xe1)&(c3>=4)&(c3<=6))|((c1==0xe1)&(c3>=4)&(c3<=6))))[0]:
        if i<2 or i+4>len(W): continue
        sz=int(c[i])>>3&3;n=4 if sz==0 else 3;tp=None
        for b,ln in((i-2,n+1),(i-3,n+2)):
            if b>=0 and int(W[b]>>24) in(n,n+1,n+2):
                for k in range(b+1,i):
                    if W[k]>>24==0xe1: tp=int(W[k])
                break
        if tp is None: continue
        w=[int(q) for q in W[i:i+4]];ww,hh=((w[3]&0x3ff,w[3]>>16&0x1ff) if sz==0 else ((1,1),(8,8),(16,16))[sz-1])
        S.add(((tp&15)*64,(tp>>4&1)*256,4<<(tp>>7&3),w[2]&255,w[2]>>8&255,ww,hh))
    return S
seen=set()
def scan(core,ram=None):
    ram=C.string_at(core.retro_get_memory_data(2),0x200000)
    P=prims(ram);v=vram(core);new=[]
    pr=[]
    for tx,ty,bpp,u,w0,w,h in P:
        if bpp in(4,8) and 0<w<=256 and 0<h<=256: k=16//bpp;pr.append((bpp,tx*k+u,ty+w0,w,h))
    if not pr: return []
    A=np.array(pr)
    for id,bpp,vx,vy,a,x,y in R:
        if id in seen: continue
        h,w=a.shape;k=16//bpp;X=vx*k+x;Y=vy+y
        ix=np.minimum(A[:,1]+A[:,3],X+w)-np.maximum(A[:,1],X);iy=np.minimum(A[:,2]+A[:,4],Y+h)-np.maximum(A[:,2],Y)
        ok=(A[:,0]==bpp)&(ix>=min(w,7)*.8)&(iy>=min(h,7)*.8)
        if ok.any() and (crop(v,bpp,vx,vy,x,y,w,h)==a).all(): seen.add(id);new.append(id)
    return new
