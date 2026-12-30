"""bot.py 포트 시작상태 출력 최대초 [short] [win|lose] [stop=n]: 페넌트/시나리오 자동 진행. 상태가 바뀔 때마다 화면 저장"""
import random,sys,os,time,pickle,glob;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image,ImageDraw
P,st,out,mx=sys.argv[1:5];O=sys.argv[5:];e=Emu(int(P));T=time.time();NM=pickle.load(open('work/covn.pkl','rb'))
e(cmd='load',path=os.path.abspath('work/s/%s.st'%st));e.run(2)
e.ev("import sys,os,importlib\nos.chdir(%r)\nsys.path.insert(0,'tools')\nimport covlib\nimportlib.reload(covlib)\nresult=1"%os.getcwd())
K=[];G=set();last=None;n=0;games=0;same=0;log=open('work/v/bot_%s.txt'%out,'w',encoding='utf8')
def snap(t):
    g='work/s/_b%s.png'%P;e.shot(g);im=Image.open(g).convert('RGB').resize((350,240));ImageDraw.Draw(im).text((2,0),t,fill=(255,255,0));K.append(im);log.write(t+'\n');log.flush()
    if len(K)%16==0: dump()
def dump():
    pg=(len(K)-1)//16;q=K[pg*16:]
    S=Image.new('RGB',(1400,(len(q)+3)//4*240))
    for j,k in enumerate(q): S.paste(k,(j%4*350,j//4*240))
    S.save('work/s/%s_%02d.png'%(out,pg))
CODE="import covlib\nm=C.string_at(core.retro_get_memory_data(2)+0xe8700,0x1800)\nresult=[m[0xbc],m[0xbe],m[0x16b2],m[0xa50],m[0xa60],m[0x1666],covlib.scan(core)]"
hold=0;side=0
while time.time()-T<float(mx):
    top,sub,half,a,b,outs,new=e.ev(CODE);G|=set(new)
    k=(top,sub if top!=4 else 0)
    if 'stop=%d,%d'%k in O: e.run(60);snap('정지');break
    if k!=last:
        e.run(50);snap('%d %s->%s g%d h%d %d:%d'%(n,last,k,games,half,a,b))
        if top==4: games+=1;side=e.read(0x800e9c99,1)[0]&1;log.write('  D '+e.read(0x800e87d4,28).hex(' ')+' | '+' '.join(e.read(x,1).hex() for x in(0x800e9170,0x800e9180,0x800e91a0,0x800e96e6,0x800e9c1d,0x800e9c48,0x800e9c4c,0x800e9c57,0x800e9c71,0x800e9c96,0x800e9c99))+'\n')
        last=k;hold=0;continue
    if new: snap('%d +%s'%(n,NM[new[0]].split(' ',3)[-1].encode('unicode_escape').decode()[:20]))
    if top==4 and 'short' in O and half<16 and outs==0: e(cmd='write',addr='800e9db2',hex='1010')
    if top==4 and 'short' in O and half>=16 and outs<2: e(cmd='write',addr='800e9d66',hex='0202')
    if top==4 and half>=16:
        if 'win' in O or 'lose' in O:
            u=side if 'win' in O else 1-side
            if (a,b)!=((9,0) if u==0 else (0,9)): e(cmd='write',addr='800e9150',hex='09' if u==0 else '00');e(cmd='write',addr='800e9160',hex='09' if u==1 else '00')
    hold+=1
    b_=('b','b','b','a') if top==4 else ('b',)
    if top==4:
        e(cmd='buttons',hold=[random.choice(('left','right','down','up'))] if random.random()<.8 else []);e.tap('b',4,14)
        if n%4==3: e(cmd='buttons',hold=[])
    elif top==6 and sub in(3,9,13): e(cmd='buttons',hold=[]);e.tap('down',4,20);e.tap('down',4,20);e.tap('b',4,60)
    elif top==6 and sub in(4,10,14): e(cmd='buttons',hold=[]);e.tap('right',4,20) if hold<=1 and games<=1 else 0;e.tap('b',4,60)
    else: e(cmd='buttons',hold=[]);e.tap('b',4,60)
    n+=1
    if top!=4 and hold%40==39: snap('%d hold %s'%(n,k));e.tap(('down','right','up','start')[hold//40%4],4,30)
dump();e(cmd='save',path=os.path.abspath('work/s/%s.st'%out));pickle.dump(G,open('work/seen_b%s.pkl'%out,'wb'));log.write('끝 경기 %d 걸음 %d 상태 %s\n'%(games,n,last))
