"""shot.py 포트 상태 "키:프레임 ... =파일" : 배포용 화면(640x480) 저장"""
import sys,os;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image
P,st,seq=sys.argv[1:4];e=Emu(int(P));M=dict(X='b',O='a',S='start',U='up',D='down',L='left',R='right',s='y',T='x')
if st!='-': e(cmd='load',path=os.path.abspath('work/s/%s.st'%st));e.run(2)
for q in seq.split():
    if q[0]=='=':
        t='work/s/_sh%s.png'%P;e.shot(t);im=Image.open(t).convert('RGB');w,h=im.size;x=(w-320)//2
        im.crop((x,0,x+320,h)).resize((640,h*2),0).save('work/repo/docs/images/%s.png'%q[1:])
    elif q[0]=='@': e(cmd='save',path=os.path.abspath('work/s/%s.st'%q[1:]))
    else:
        k,f=q.split(':');e.run(int(f)) if k=='-' else e.tap(M[k],4,int(f))
