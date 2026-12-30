"""scen.py 포트 시작상태 출력 최대초: 시나리오 12개를 차례로 클리어하고 결말까지"""
import random,sys,os,time;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image,ImageDraw
P,st,out,mx=sys.argv[1:5];e=Emu(int(P));T=time.time();K=[];log=open('work/v/bot_%s.txt'%out,'w',encoding='utf8')
V={4,9,10}                     # 우리가 선공인 시나리오
def snap(t):
    g='work/s/_b%s.png'%P;e.shot(g);im=Image.open(g).convert('RGB').resize((350,240));ImageDraw.Draw(im).text((2,0),t,fill=(255,255,0));K.append(im);log.write(t+'\n');log.flush()
    if len(K)%16==0 or 1:
        pg=(len(K)-1)//16;q=K[pg*16:];S=Image.new('RGB',(1400,(len(q)+3)//4*240))
        for j,k in enumerate(q): S.paste(k,(j%4*350,j//4*240))
        S.save('work/s/%s_%02d.png'%(out,pg))
e(cmd='load',path=os.path.abspath('work/s/%s.st'%st));e.run(2)
B=lambda a:e.read(a,1)[0]
def tap(b,w=60): e(cmd='buttons',hold=[]);e.tap(b,4,w)
last=None;n=0;O=None;Q=[int(q) for q in sys.argv[5].split(',')] if len(sys.argv)>5 else list(range(1,13));cur=Q[0]
while time.time()-T<float(mx):
    k=(B(0x800e87bc),B(0x800e87be))
    if k[0]==4: k=(4,0)
    if cur==3 and O and k==(6,4): log.write('  retry\n');e(cmd='load',path=os.path.abspath('work/s/_o%s.st'%P));e.run(random.randint(3,60));continue
    if k!=last:
        e(cmd='buttons',hold=[]);e.run(60);snap('%d s%d %s->%s'%(n,cur,last,k));last=k;hold=0
    n+=1;hold+=1
    if k[0]==4:
        o=(B(0x800e9db2),B(0x800e9d66))
        if cur==3 and o!=O and o[1]<3: O=o;e(cmd='save',path=os.path.abspath('work/s/_o%s.st'%P));log.write('  out %s\n'%(o,));log.flush()
        w='00','09'
        if cur in V: w='09','00'
        e(cmd='write',addr='800e9150',hex=w[0]);e(cmd='write',addr='800e9160',hex=w[1])
        if B(0x800e9db2)<16 and cur!=3: e(cmd='write',addr='800e9db2',hex='1010')
        if B(0x800e9d66)<2 and cur!=3: e(cmd='write',addr='800e9d66',hex='0202')
        if B(0x800e9d64)<2 and B(0x800e9d66)<3: e(cmd='write',addr='800e9d64',hex='0200')
        if n%50>=30:                 # 수비: 방향만 길게 눌러 공을 주우러 감
            v=random.choice((['left'],['right'],['up'],['down'],['left','up'],['left','down'],['right','up'],['right','down']));e(cmd='buttons',hold=v);e.run(random.choice((25,50,90)));e(cmd='buttons',hold=[])
            if n%50==49: e.tap(random.choice('ab'),4,30)
            continue
        e(cmd='buttons',hold=[random.choice(('left','right','down','up'))] if random.random()<.8 else []);e.tap('b',4,14)
        if n%4==3: e(cmd='buttons',hold=[])
    elif k==(2,2) and cur<13:
        for _ in range(12):
            r1,c1=divmod(cur-1,4);c0,r0=B(0x800e92ee),B(0x800e92ef)
            if r0!=r1: tap('down' if r1>r0 else 'up',30)
            elif c0!=c1: tap('right' if c1>c0 else 'left',30)
            else: break
        snap('pick %d'%cur);tap('b')
    elif k[0]==6 and k[1] in(1,2,3,4):
        if hold==1: e.run(120);snap('result s%d %s'%(cur,k))
        if hold==1:
            if cur in Q: Q.remove(cur)
            if k[1] in(3,4): Q.append(cur)
            elif k[1] in(1,2): e(cmd='save',path=os.path.abspath('work/s/%s_c.st'%out))
            log.write('남음 %s\n'%Q);cur=Q[0] if Q else 99
        tap('b')
    elif k[0]==6 and hold%12==0: snap('%d %s'%(n,k));tap('b')
    elif k[0]==1 and hold>6: break
    else: tap('b')
snap('end %d'%cur);e(cmd='save',path=os.path.abspath('work/s/%s.st'%out))
