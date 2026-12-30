"""watch.py 포트 시작상태 출력 걸음프레임 최대초 [준비단계|-] [반복버튼들] : 진행하며 새 화면만 모음"""
import sys,os,time;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image,ImageDraw
import numpy as np
P,st,out,step,mx=sys.argv[1:6];e=Emu(int(P));step=int(step);T=time.time();pre=sys.argv[6].split() if len(sys.argv)>6 and sys.argv[6]!='-' else [];rep=sys.argv[7].split() if len(sys.argv)>7 else []
B={'O':'a','X':'b','T':'x','Q':'y','U':'up','D':'down','L':'left','R':'right','S':'start'}
if st!='-': e(cmd='load',path=os.path.abspath('work/s/%s.st'%st));e.run(2)
def pr(s):
    b,*n=s.split(':');n=int(n[0]) if n else 30
    e.run(n) if b=='-' else e.tap(B.get(b,b),6,n)
for s in pre: pr(s)
import pickle
NM=pickle.load(open('work/covn.pkl','rb'));K=[];G=set();i=0;ROOT=os.getcwd()
INI="import sys,os,importlib\nos.chdir(%r)\nsys.path.insert(0,'tools')\nimport covlib\nimportlib.reload(covlib)\nresult=1"%ROOT
e(cmd='eval',code=INI);import glob
old=set().union(*[set(pickle.load(open(f,'rb'))) for f in glob.glob('work/seen*.pkl')])
if '--all' not in sys.argv: e(cmd='eval',code='import covlib\ncovlib.seen|=set(%r)\nresult=1'%sorted(old))
for c in ():pass
while time.time()-T<float(mx):
    if rep: pr(rep[i%len(rep)])
    else: e.run(step)
    i+=1;n=e(cmd='eval',code='import covlib\nresult=covlib.scan(core)')['result']
    if n:
        G|=set(n);g='work/s/_w%s.png'%P;e.run(1);e.shot(g);im=Image.open(g).convert('RGB')
        if im.width>400: im=im.resize((im.width//2,im.height//(2 if im.height>300 else 1)))
        im=im.resize((350,240));ImageDraw.Draw(im).text((2,0),'%d +%d'%(i,len(n)),fill=(255,255,0));K.append(im)
        print(i,flush=True,*[NM[q].split(' ',3)[-1] for q in n])
import glob
pickle.dump(G,open('work/seen_w%s.pkl'%out,'wb'));old|=G
e(cmd='save',path=os.path.abspath('work/s/%s.st'%out))
for p in range(0,len(K),16):
    q=K[p:p+16];S=Image.new('RGB',(4*350,(len(q)+3)//4*240))
    for j,k in enumerate(q): S.paste(k,(j%4*350,j//4*240))
    S.save('work/s/%s_%d.png'%(out,p//16))
print(out,'걸음',i,'화면',len(K),'새 칸',len(G),'누적 %d/%d'%(len(old),len(NM)))
