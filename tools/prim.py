"""RAM 속 GPU 명령에서 텍스처 칸 수집: (tx,ty,bpp,clutx,cluty,u,v,w,h,x,y)"""
import struct,sys
import numpy as np
def prims(r):
    W=np.frombuffer(r[:len(r)&~3],'<u4').astype(np.int64);S=set()
    c=W>>24
    for i in np.where((c>=0x2c)&(c<=0x2f))[0]:      # POLY_FT4
        if i<1 or i+8>=len(W) or (W[i-1]>>24)!=9: continue
        w=W[i:i+9];xs=[(int(w[k])&0xffff) for k in(1,3,5,7)];ys=[int(w[k])>>16 for k in(1,3,5,7)]
        us=[int(w[k])&255 for k in(2,4,6,8)];vs=[int(w[k])>>8&255 for k in(2,4,6,8)];cl=int(w[2])>>16;tp=int(w[4])>>16
        sx=lambda v:(v&0x7ff)-(0x800 if v&0x400 else 0)
        S.add(((tp&15)*64,(tp>>4&1)*256,4<<(tp>>7&3),(cl&63)*16,cl>>6,min(us),min(vs),max(us)-min(us)+0,max(vs)-min(vs)+0,min(map(sx,xs)),min(map(sx,ys)),'P'))
    for i in np.where((c>=0x64)&(c<=0x7f)&((c&4)>0))[0]:
        if i<2: continue
        op=int(c[i]);sz=op>>3&3;n=(4 if sz==0 else 3)
        tp=None
        for b,ln in((i-1,n),(i-2,n+1),(i-3,n+2)):
            if b>=0 and (W[b]>>24) in(n,n+1,n+2):
                for k in range(b+1,i):
                    if W[k]>>24==0xe1: tp=int(W[k])
                break
        else: continue
        w=[int(q) for q in W[i:i+4]];x=w[1]&0x7ff;x-=0x800 if x&0x400 else 0;y=w[1]>>16&0x7ff;y-=0x800 if y&0x400 else 0
        u=w[2]&255;v=w[2]>>8&255;cl=w[2]>>16
        ww,hh=((w[3]&0x3ff,w[3]>>16&0x1ff) if sz==0 else ((1,1),(8,8),(16,16))[sz-1])
        if tp is None: tp=-1;S.add((-1,-1,0,(cl&63)*16,cl>>6,u,v,ww,hh,x,y,'S'));continue
        S.add(((tp&15)*64,(tp>>4&1)*256,4<<(tp>>7&3),(cl&63)*16,cl>>6,u,v,ww,hh,x,y,'S'))
    return S
if __name__=='__main__':
    for s in sys.argv[1:]:
        P=prims(open('work/s/%s.ram'%s,'rb').read());print(s,len(P));[print(p) for p in sorted(P)[:80]]
