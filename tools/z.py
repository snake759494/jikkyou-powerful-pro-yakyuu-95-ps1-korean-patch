"""z.py 포트 불러올상태|- 저장상태|- 출력 단계...  단계 버튼[*누름]:대기[!] / -:대기 / @이름(상태저장) / w주소=헥스 / #(강제촬영)"""
import sys,os,time;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image,ImageDraw
import numpy as np
P=sys.argv[1];e=Emu(int(P));st,sv,out=sys.argv[2:5];K=[];last=None;T=time.time()
ap=lambda s:os.path.abspath('work/s/%s.st'%s)
if st!='-': e(cmd='load',path=ap(st));e.run(2)
B={'O':'a','X':'b','T':'x','Q':'y','U':'up','D':'down','L':'left','R':'right','S':'start','E':'select','L1':'l','R1':'r','L2':'l2','R2':'r2'}
ks=[]
for s in ' '.join(sys.argv[5:]).split():
    if '^' in s: a,n=s.split('^');ks+= [a]*int(n)
    else: ks.append(s)
for i,s in enumerate(ks):
    if time.time()-T>100: print('시간초과',i);break
    if s[0]=='@': e(cmd='save',path=ap(s[1:]));continue
    if s[0]=='w': a,h=s[1:].split('=');e(cmd='write',addr=a,hex=h);continue
    f=s=='#'
    if not f:
        q=s.endswith('!');b,*n=s.rstrip('!').split(':');n=int(n[0]) if n else 30
        if b=='-': e.run(n)
        else: b,*h=b.split('*');e.tap(B.get(b,b),int(h[0]) if h else 6,n)
        if q: continue
    g='work/s/_v%s.png'%P;e.shot(g);im=Image.open(g).convert('RGB')
    if im.width>400: im=im.resize((im.width//2,im.height//(2 if im.height>300 else 1)))
    im=im.copy();v=np.asarray(im).astype(int)
    if f or last is None or v.shape!=last.shape or (abs(v-last).sum(2)>60).mean()>.002:
        ImageDraw.Draw(im).text((2,0),'%d %s'%(i,s),fill=(255,255,0));K.append(im);last=v
if sv!='-': e(cmd='save',path=ap(sv))
if not K: sys.exit()
W=max(k.width for k in K);H=max(k.height for k in K);C=min(4,max(1,len(K)))
S=Image.new('RGB',(C*W,(len(K)+C-1)//C*H))
for i,k in enumerate(K): S.paste(k,(i%C*W,i//C*H))
S.save('work/s/%s.png'%out);print(len(K),W,H,'%.0fs'%(time.time()-T))
