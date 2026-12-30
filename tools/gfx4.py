"""구장 전경 그림(LG1~11) 광고판 한글"""
import numpy as np
from draw import big,px,dil,sh,FN
import draw
from lg import load,img,pal
PLT=None
def near(rgb): return int(((PLT.astype(int)-np.array(rgb))**2).sum(1)[1:].argmin())+1
RED=(225,20,40);WH=(248,248,248);NV=(0,0,120)
class B:
    def __init__(s,n):
        global PLT
        d,m,t=load(n);PLT=pal(d[:512]);s.n=n;s.d=d;s.m=m;s.t=t;s.o=img(n)[1];s.a=s.o.copy()
    def rect(s,x,y,w,h):
        x0=max(x,0);x1=min(x+w,1280);return x0,x1,y,y+h
    def fill(s,x,y,w,h,mode='row',src=None):
        """row: 왼쪽 바로 옆 픽셀을 줄마다 늘임 / row2: 2칸 무늬 / 색"""
        x0,x1,y0,y1=s.rect(x,y,w,h)
        for yy in range(y0,y1):
            for xx in range(x0,x1):
                if isinstance(mode,tuple): v=near(mode)
                elif mode=='row': v=s.o[yy,src if src is not None else x-1]
                elif mode=='row2': q=src if src is not None else x-2;v=s.o[yy,q+((xx-q)&1)]
                s.a[yy,xx]=v
    def put(s,m,x,y,fg,ol=None,diag=True):
        """마스크 m 을 (x,y)에. fg: 색 또는 세로 색띠 목록 또는 칸별 색(열 함수)"""
        h,w=m.shape;M=np.zeros((h+4,w+4),bool);M[2:-2,2:-2]=m;O=dil(M,diag) if ol else M
        ys=np.where(M.any(1))[0];a,b=ys.min(),ys.max()+1;F=[near(c) for c in fg] if isinstance(fg,list) else [near(fg)];o=near(ol) if ol else 0
        for yy in range(h+4):
            for xx in range(w+4):
                X=x+xx-2;Y=y+yy-2
                if not(0<=X<1280): continue
                if M[yy,xx]: s.a[Y,X]=F[(yy-a)*len(F)//(b-a)]
                elif O[yy,xx]: s.a[Y,X]=o
    def small(s,t,x,y,w,fg,fn='7',ol=None,gap=None,al='c',sp=2):
        for g in ((gap,) if gap is not None else (1,0,-1)):
            if draw.width(t,fn,g,sp)<=w: break
        m=px(t,w,fn=(fn,g,sp),al=al);s.put(m,x,y,fg,ol,diag=False)
    def wide(s,t,x,y,w,h,fg,ol=None,f='eHv',th=.42,gap=1,maxr=1.3,**k): s.put(big(t,w,h,f,gap,maxr,th,**k),x,y,fg,ol)
    def multi(s,t,x,y,w,h,cols,ol,gap=2,f='eHv'):
        q=(w-gap*(len(t)-1))/len(t);ms=[]
        for i,c in enumerate(t): ms.append((big(c,int(q),h,f,0,2,.42),int(x+i*(q+gap)),cols[i%len(cols)]))
        for m,X,c in ms: s.put(m,X,y,c,ol)
        for m,X,c in ms: s.put(m,X,y,c)
    def vert(s,t,x,y,w,step,fg,fn='9'):
        for i,c in enumerate(t):
            g,_=draw.gl(c,fn);s.put(g,x+(w-g.shape[1]+1)//2,y+i*step+(step-g.shape[0])//2,fg)
    def done(s):
        """바뀐 칸만 타일 재배치 (원래 안 쓰인 타일은 건드리지 않음)"""
        m=s.m.copy();t=s.t.copy();ch=[(y,x) for y in range(120) for x in range(160) if (s.a[y*8:y*8+8,x*8:x*8+8]!=s.o[y*8:y*8+8,x*8:x*8+8]).any()]
        C=set(ch);keep={int(m[y,x])&0x3fff for y in range(120) for x in range(160) if (y,x) not in C};old={int(m[y,x])&0x3fff for y,x in ch}
        top=int((m&0x3fff).max());free=sorted(old-keep)+[i for i in range(top+1,len(t)) if not t[i].any()];tot=len(free);D={}
        for k in keep:
            q=t[k] if k<len(t) else None
            if q is not None: D.setdefault(q.tobytes(),k)
        need=0
        if s.n==5:            # 타일이 모자라 거의 같은 관중석 타일 24쌍을 합침
            K=np.array(sorted(k for k in keep if k<len(t)));V=PLT[t[K]].reshape(len(K),-1).astype(np.float32);N=(V*V).sum(1);d2=N[:,None]+N[None]-2*V@V.T;d2[np.tril_indices(len(K))]=1e12
            used=set();n=0
            for q in np.argpartition(d2.ravel(),400)[:400][np.argsort(d2.ravel()[np.argpartition(d2.ravel(),400)[:400]])]:
                i,j=divmod(int(q),len(K));A_,B_=int(K[i]),int(K[j])
                if A_ in used or B_ in used: continue
                hit=(m&0x3fff)==B_;m[hit]=(m[hit]&0xc000)|A_;used|={A_,B_};free.append(B_);tot+=1;n+=1;D.pop(t[B_].tobytes(),None);D[t[A_].tobytes()]=A_
                if n==24: print('합친 타일 최대 차이',float(d2[i,j])**.5);break
        for y,x in ch:
            q=s.a[y*8:y*8+8,x*8:x*8+8]
            for f,r in((0,q),(0x8000,q[:,::-1]),(0x4000,q[::-1]),(0xc000,q[::-1,::-1])):
                if r.tobytes() in D: m[y,x]=D[r.tobytes()]|f;break
            else:
                need+=1
                if not free: continue
                k=free.pop(0);t[k]=q;D[q.tobytes()]=k;m[y,x]=k
        print('LG%d 바뀐 칸 %d, 새 타일 %d, 총 %d 남은 %d'%(s.n,len(ch),need,tot,len(free)),'!!부족' if need>tot else '');s.bad=need>tot
        d=bytearray(s.d);d[0x200:0x9800]=m.astype('<u2').tobytes();b=t.tobytes();d[0xe300:0xe300+len(b)]=b;assert len(d)==len(s.d);return bytes(d)
G=[(250,70,90),(240,20,50),(200,10,20)];PO='파로디우스다!';TB=[(240,40,30),(250,200,30),(40,170,60)]
def paro(b,x,y,w,h,bx=None,ol=NV,fg=G,mode='row',src=None):
    q=bx or (x-1,y-1,w+2,h+2);b.fill(*q,mode,src);b.wide(PO,x,y,w,h,fg,ol)
def win(b,x,y,w,bx,mode='row',src=None): b.fill(*bx,mode,src);b.small('윈비의 1/8 패닉',x,y,w,(20,30,170),'7',gap=1)
def make():
    R={}
    b=B(1);b.fill(484,237,38,12);b.small('펜타로',484,238,36,(200,200,200),'9',gap=1);b.fill(758,237,40,12);b.small('다코스케',758,238,40,(200,200,200),'9',gap=0)
    keep=b.o[217:223,908:958].copy();b.fill(873,175,124,48,(0,150,150))
    for y in range(188,222):
        r=56*(1-((y-205)/19)**2)**.5
        for x in range(935-int(r),935+int(r)): b.a[y,x]=near((250,160,20)) if abs(x-935)>r-3 or y>219 or y<190 else near((30,0,130))
    b.wide('극상',914,175,42,17,[(250,230,60),(250,190,40),(240,130,20)],(30,0,130));b.wide(PO,879,194,112,21,G,WH,gap=2);b.a[217:223,908:958]=keep;b.a[173:224,0:39]=b.a[173:224,960:999];R[1]=b.done()
    b=B(2)
    for x in(274,984): b.fill(x,136,22,96,(240,240,240));b.vert('극상파로디우스다!',x,135,22,10,(210,30,0),'9')
    for x in(257,977): b.fill(x,243,46,13,(225,30,0));b.wide('다코스케',x+1,243,44,12,WH,None)
    b.fill(418,151,92,33,'row',416);b.small('실황',424,153,22,(250,230,40),'9',(0,80,20),gap=1);b.wide('파워풀',420,166,37,14,[(150,80,210),(110,30,160)],(250,220,40));b.wide('프로야구',460,153,48,27,[(250,240,60),(250,190,30),(230,130,10)],(110,20,0))
    LT=(200,210,240);f=lambda x,y,w,t,h=8:(b.fill(x,y,w,h,'row',x-2),b.small(t,x,y,w,LT,'7'))
    f(823,155,58,'로드 브리티시',8);f(760,185,50,'구형파구락부');f(890,185,50,'구형파구락부');f(824,215,50,'펜타로X',10);b.fill(832,185,23,7,'row',816);b.small('트윈비',832,184,23,LT,'7',gap=0);f(774,242,33,'마도카',10);f(893,242,34,'마도카',10);f(821,242,60,'치치빈타리카',10)
    b.fill(737,184,12,23,'row',735);b.vert('청주',737,184,12,11,LT,'9');b.fill(735,208,18,33,'row',733);b.put(big('극',15,14,'eHv',0,2),736,209,LT);b.put(big('상',15,14,'eHv',0,2),736,225,LT);b.fill(951,184,12,57,'row',949);b.vert('환상수호전',951,185,12,11,LT,'9');R[2]=b.done()
    b=B(4);b.fill(688,154,77,16,(248,248,240));b.small('트윈비 대전퍼즐다마',690,159,73,(170,170,160),'7',gap=1,sp=2)
    win(b,802,213,61,(794,211,80,13),src=793);win(b,-16,213,61,(-24,211,80,13),src=58);paro(b,340,212,67,12,(334,211,80,14),src=330);paro(b,1247,212,67,12,(1240,211,80,14),src=1237);R[4]=b.done()
    b=B(5);b.fill(20,218,72,10,(248,248,240));b.small('모르겠슈~!!',22,219,66,(170,170,160),'7',gap=1)
    for y in range(228,231):
        for x in range(20,75): b.a[y,x]=near((248,248,240))
    for x in(183,1036): b.fill(x-1,218,65,14,(248,248,240));b.multi('트윈비',x+4,218,54,12,TB,(0,0,170))
    for x in(341,878): win(b,x,221,61,(x-1,219,64,13),(170,180,250))
    for x in(413,1111): paro(b,x,218,66,12,(x-2,217,71,15),src=x-3)
    for x in(-33,490,745):
        for y in range(219,231):
            for xx in range(max(x-1,0),x+46):
                if (PLT[b.o[y,xx]].astype(int)*(1,1,0)).sum()>250 and (y<227 or xx<760): b.a[y,xx]=near((20,90,220))
                elif y<227: b.a[y,xx]=near((20,90,220))
        for y in range(226,232):
            for xx in range(max(x-1,0),x+46):
                if abs(PLT[b.o[y,xx]].astype(int)-PLT[near((170,210,250))]).sum()<90: b.a[y,xx]=near((20,90,220))
        b.small('대전퍼즐다마',x,219,46,(170,210,250),'7')
    for o in(0,664):
        for i,c in enumerate('파워프로'): b.fill(275+o+i*20,180,11,8,(20,90,220));b.small(c,274+o+i*20,180,13,(250,200,100),'7')
    for x in(285,975): b.fill(x,246,21,8,(250,210,70));b.small('코나미',x,246,21,(130,70,10),'7',gap=0)
    for x in(548,720): b.fill(x,275,8,26,'row',x-1);b.vert('코나미',x,274,8,7,(230,180,30),'7')
    R[5]=b.done()
    b=B(6)
    for x in(289,-31,1160): b.fill(x-2,222,74,18,(248,248,248));b.multi('트윈비',x+4,223,60,14,TB,(0,0,170))
    OR=[(230,30,20),(240,80,20),(250,170,40)]
    for x,y in((1001,224),(1241,202)): paro(b,x,y,67,12,(x-2,y-2,72,17),NV,[(200,20,20),(240,90,30),(250,180,60)],'row2',x-3)
    CR=(240,230,190);b.fill(530,220,104,13,'row',527);b.wide('환상수호전',536,221,90,11,CR,f='dEb',gap=4);b.fill(650,234,100,13,'row',647);b.wide('구형파 구락부',655,235,90,11,CR,f='dEb',gap=3);R[6]=b.done()
    b=B(8);paro(b,233,165,60,13,(230,163,65,21),mode=(208,216,216));b.fill(366,165,63,17,(120,190,250));b.multi('트윈비',370,169,55,12,TB,(0,0,130))
    b.fill(851,160,61,17,(248,248,232));b.multi('트윈비',854,162,54,13,TB,(0,0,130));win(b,853,178,57,(851,177,61,12),(160,90,170));R[8]=b.done()
    b=B(9)
    for x in(478,788): b.fill(x,170,14,37,(0,48,8));b.a[171:206,x-1]=b.o[180,x-1];b.a[171:206,x+14]=b.o[180,x+14];[b.put(big(c,12,8,'eHv',0,1.6,.42),x+1,170+i*9+1,((250,90,110),(250,80,50),(240,130,10),(250,90,0))[i]) for i,c in enumerate('파워프로')]
    b.fill(666,203,42,8,'row',664);b.small('그린스타디움',666,203,42,(170,180,170),'7');R[9]=b.done()
    b=B(10);b.fill(300,206,46,23,'row2',296);b.wide('극상',303,208,40,19,[(250,210,70),(250,170,40),(230,120,20)],(20,20,110),gap=3);R[10]=b.done()
    b=B(11)
    for x in(315,-5,789,1109): b.fill(x-1,195,62,14,'row',max(x-3,60) if x>0 else 60);b.multi('트윈비',x+3,196,52,12,TB,(20,20,110))
    for x in(124,444,918,1238): b.fill(x-1,195,40,15,(250,180,70));b.wide('퍼즐다마',x,196,37,13,(230,20,20),(20,20,110))
    for x in(247,1017): b.fill(x,168,16,67,(20,100,240));b.vert('극상파로디우스',x,169,16,9,WH,'7')
    R[11]=b.done();return R
if __name__=='__main__':
    from PIL import Image
    R=make();import lg,pickle
    for n,d in R.items():
        m=np.frombuffer(d[0x200:0x9800],'<u2').reshape(120,160);t=np.frombuffer(d[0xe300:],'u1').reshape(-1,8,8);lg.load=lambda n,q=(d,m,t):q
        Image.fromarray(lg.img(n)[0]).save('work/v/kg%d.png'%n)
