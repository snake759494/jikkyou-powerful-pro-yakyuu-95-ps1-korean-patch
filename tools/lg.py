"""구장 전체 그림 조립: 160x120 칸 지도 + 8x8 8비트 타일"""
import numpy as np
from PIL import Image
def pal(b):
    a=np.frombuffer(b,'<u2').astype(int);return np.stack([(a&31)<<3,(a>>5&31)<<3,(a>>10&31)<<3],-1).astype('uint8')
def load(n):
    d=open('work/f/POW_LG%d.CPE'%n,'rb').read();m=np.frombuffer(d[0x200:0x9800],'<u2').reshape(120,160);t=np.frombuffer(d[0xe300:],'u1');t=t[:len(t)//64*64].reshape(-1,8,8);return d,m,t
def img(n):
    d,m,t=load(n);o=np.zeros((960,1280),np.uint8)
    for y in range(120):
        for x in range(160):
            v=int(m[y,x]);k=v&0x3fff
            if k>=len(t): continue
            q=t[k]
            if v&0x8000: q=q[:,::-1]
            if v&0x4000: q=q[::-1]
            o[y*8:y*8+8,x*8:x*8+8]=q
    return pal(d[:512])[o],o
if __name__=='__main__':
    for n in range(1,12): Image.fromarray(img(n)[0]).save('work/v/lg%d.png'%n)
