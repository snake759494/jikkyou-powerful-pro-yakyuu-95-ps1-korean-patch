import sys;sys.path.insert(0,'tools')
from res import *;from dump import idx
from PIL import Image,ImageDraw
import numpy as np
PAL=np.array([(0,0,40),(255,255,255),(200,200,200),(150,150,150),(255,80,80),(255,160,0),(255,255,0),(0,200,0),(0,220,220),(60,120,255),(180,80,255),(255,120,200),(140,80,20),(90,90,90),(0,100,60),(120,0,0)],np.uint8)
def get(n,p):
    e=[e for e in ents(n) if e[8]&0xffffff==p][0];r,_=dec(data(n),e[8]-base(n));return idx(r,e[5],e[6]),e
def view(L,out,S=3,C=3,src=get):
    W=128*S+18;H=128*S+14;R=-(-len(L)//C);M=Image.new('RGB',(W*C,H*R));D=ImageDraw.Draw(M)
    for k,(n,p) in enumerate(L):
        im,e=src(n,p);X,Y=k%C*W+16,k//C*H+12
        M.paste(Image.fromarray(PAL[im]).resize((im.shape[1]*S,im.shape[0]*S),0),(X,Y));D.text((X,Y-12),'%s %x (%d,%d)'%(n,p,e[3],e[4]),fill=(255,255,0))
        for v in range(0,128,16):
            D.text((X-15,Y+v*S),str(v),fill=(160,255,160))
            D.line((X,Y+v*S,X+im.shape[1]*S,Y+v*S),fill=(255,0,255) if v%32==0 else (90,0,90))
            D.line((X+v*S,Y,X+v*S,Y+128*S),fill=(255,0,255) if v%32==0 else (90,0,90))
    M.save('work/v/%s.png'%out)
T1=[0x1319c0,0x13233c,0x133108,0x133da0,0x134cc4,0x135b68,0x1366c0,0x137510,0x138508,0x13d224,0x13de7c,0x13ecd0,0x13fdbc,0x141154,0x141fb8,0x142a68,0x14370c,0x144370,0x14508c,0x158700,0x158d4c,0x1594f4,0x159b84,0x15a64c,0x15dc4c,0x15f7e8,0x15ff3c,0x17435c,0x1749dc,0x1755c4,0x176070,0x176494]
T2=[('D2',x) for x in(0x182b34,0x183814,0x1843dc,0x184cf0,0x187770,0x188224,0x189304,0x18a04c,0x18ae3c)]+[('D3',0x19d850),('EXE',0xb7b60),('EXE',0xb89bc)]
T1=[('D1',x) for x in T1]
if __name__=='__main__':
    A=T1+T2
    for i in range(0,len(A),6): view(A[i:i+6],'g%d'%(i//6))
