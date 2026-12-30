"""force2.py 포트 출력 모드,상태[,주소=값..] ... : 개인성적 EXIT 순간에 다음 장면을 바꿔 깨끗하게 봄. T= 장당 프레임"""
import sys,os,pickle;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image,ImageDraw
P,out=sys.argv[1:3];e=Emu(int(P));NM=pickle.load(open('work/covn.pkl','rb'));K=[];G=set();T=int(os.environ.get('T','150'));N=int(os.environ.get('N','6'));PX=os.environ.get('PX','0 0 0 1 1 1').split()
e(cmd='eval',code="import sys,os,importlib\nsys.path.insert(0,'tools')\nimport covlib\nimportlib.reload(covlib)\nresult=1")
W=lambda a,h:e(cmd='write',addr=a,hex=h)
def snap(t):
    G.update(e(cmd='eval',code='import covlib\nresult=covlib.scan(core)')['result']);g='work/s/_g%s.png'%P;e.shot(g);im=Image.open(g).convert('RGB').resize((350,240),0);ImageDraw.Draw(im).text((2,0),'%s st%d'%(t,e.read(0x800e87be,1)[0]),fill=(255,255,0));return im
st='work/s/ex%s.st'%P
if 1:
    e(cmd='load',path=os.path.abspath('work/s/'+os.environ.get('PN','pn')+'.st'));e.run(2);W('800e87d4','01');W('800e87be','0100000000');W('800e87bc','0600')
    for i in range(12):
        if e.read(0x800e87be,1)[0]==3: break
        e.tap('b',6,60)
    e.run(60);e.tap('down',6,20);e.tap('down',6,20);K.append(snap('준비'));e(cmd='save',path=os.path.abspath(st))
for q in sys.argv[3:]:
    m,s,*B=q.split(',');e(cmd='load',path=os.path.abspath(st));e.run(2);old=e.read(0x800e87be,1)
    e(cmd='eval',code="held.add(BTN['b'])" if False else "result=0");e.tap('b',4,0)
    for i in range(300):
        e.run(1)
        if e.read(0x800e87be,1)!=old: break
    else: print('안 바뀜',q)
    W('800e87d4','%02x'%int(m));W('800e87be','%02x00'%int(s))
    for b in B: a,h=b.split('=');W(a,h)
    for t in range(N):
        if PX[t%len(PX)]=='1': e.tap('b',6,T-6)
        else: e.run(T)
        K.append(snap('%s,%s t%d'%(m,s,t)))
C=4;S=Image.new('RGB',(350*C,240*((len(K)+C-1)//C)))
for i,k in enumerate(K): S.paste(k,(i%C*350,i//C*240))
S.save('work/s/%s.png'%out);print(out,[NM[i].split(' ',3)[-1] for i in G]);pickle.dump(G,open('work/seen_%s.pkl'%out,'wb'))
