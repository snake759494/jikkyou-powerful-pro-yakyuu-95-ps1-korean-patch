"""8비트 색 그림(구장 안내)과 경기 화면 회 표시"""
from gfx1 import *
from res import data,base,dec
from dump import idx
E8=set()
def s8(p):
    k=('D1',p)
    if k not in SH:
        a=idx(dec(data('D1'),(p|0x80000000)-base('D1'))[0],64,128,8).astype(np.uint8);SH[k]=a.copy();OR[k]=a.copy();E8.add(k)
    return k
WT=dict(fill={1},ol=12,flat=1,sd=(13,),px=1)
LOG8=0
def d8():
    def nm(p,y,s):
        k=s8(p);R(k,1,y,126,15,('T',s,(2,2,122,11),dict(fn=('11',1,4))),er=lambda o:np.full_like(o,14))
    for p,L in((0x14e408,('메이지진구 구장','나고야 구장','도쿄 돔')),(0x150d20,('한신 고시엔 구장','요코하마 스타디움','히로시마 시민구장')),(0x153aec,('세이부 라이온스 구장','그린 스타디움 고베','후지이데라 구장'))):
        for i,s in enumerate(L): nm(p,73+16*i,s)
    nm(0x156a84,97,'지바 마린 스타디움');nm(0x156a84,113,'후쿠오카 돔')
    k=s8(0x14fc64);f=lambda o:np.full_like(o,14)
    R(k,1,73,66,15,(WT,'좌  우',(4,2,50,11),dict(fn=('11',2,8),al='l')),er=f);R(k,1,89,66,15,(WT,'중  앙',(4,2,50,11),dict(fn=('11',2,8),al='l')),er=f)
    R(k,68,104,58,14,(WT,'인조잔디',(2,1,54,11),dict(fn=('11',1,4),al='r')),er=f)
    k=s8(0x1525bc);h=OR[k][72:88,0:60];R(k,0,72,58,14,(WT,'천연잔디',(2,1,54,11),dict(fn=('11',1,4),al='r')),er=f)
    def pl(o):
        im=o.copy();t=np.pad(o>0,3);e=t.copy()
        for dy in range(-3,4):
            for dx in range(-3,4):
                if abs(dy)+abs(dx)<=3: e&=np.roll(np.roll(t,dy,0),dx,1)
        im[e[3:-3,3:-3]]=30;im[np.isin(im,(1,18,19,20,21))]=30;return im
    R(k,40,88,56,32,(dict(fill={20},ol=18,core=(19,20,20,21,1),sd=(28,),on14=0),'구장 선택',(5,8,46,15),dict(sp=.25,gap=1)),er=pl)
def title():
    """타이틀: 로고는 그대로 두고 저작권 줄 위에 작은 한글 제목 자막. 아래쪽 글자 칸을 다시 배치"""
    k=s8(0x121d1c);A=SH[k];o=OR[k];A[80:128]=0
    A[80:88,0:88]=o[80:88,0:88];A[80:88,88:112]=o[112:120,0:24];A[80:88,112:128]=o[120:128,0:16];A[88:96]=o[104:112];A[112:128,8:104]=o[88:104,0:96]
    q=px("실황 파워풀 프로야구 '95",124);m=np.zeros((16,128),bool);m[1:1+q.shape[0],2:126]=q;A[96:112][dil(m)]=173;A[96:112][m]=4
TREC={0x800a3470:bytes([0,128,32,0,0x80,6,96,1,0x24,0,0xa8,0]),0x800a347c:bytes([0,128,8,0,0x80,6,88,1,0x18,0,0xc8,0]),0x800a3488:bytes([0,24,8,0,0x80+88,6,80,1,0x98,0,0xc8,0]),0x800a3494:bytes([255,16,8,0,0x80+112,6,80,1,0xc0,0,0x40,0])}
TOLD={0x800a3470:'00601000800658012c00b800',0x800a347c:'00800800800668011800c800',0x800a3488:'00180800800670019800c800',0x800a3494:'ff10080080067801c0004000'}
def exe2():
    b=('EXE',0xb89bc);r=sheet(b)[46:64,120:128];y0=np.where((r==1).any(1))[0].min();r[:]=0;m=np.zeros(r.shape,bool)
    for y,l in enumerate(('##.#.#','.#.#.#','.#.#.#','.#.###','.#.#.#','#..#.#','#..#.#','...#.#','...#.#')):
        for x,c in enumerate(l): m[y0+y,1+x]=c=='#'
    r[dil(m)]=2;r[m]=1
    a=('EXE',0xb7b60);A=sheet(a);A[32:48,0:56]=0;m=np.zeros((16,56),bool)
    def pt(c,x,w,f='9'):
        q=px(c,w,fn=(f,0,0),al='c');m[(16-q.shape[0])//2:(16-q.shape[0])//2+q.shape[0],x:x+w]|=q
    pt('회',1,10);pt('초',13,10);pt('말',29,10);q=px('구',13,fn=('11',0,0));m[2:2+q.shape[0],41:54]|=q
    A[32:48,0:56][dil(m)]=2;A[32:48,0:56][m]=1;A[32:48,24:28]=A[32:48,8:12]
    for x,w,t in((0,12,'회'),(12,12,'초'),(28,12,'말'),(40,16,'구')): LOG.append((a,x,32,w,16,t))
if __name__=='__main__':
    import gfx2;gfx2.exe();d8();exe2()
    a=PAL_=np.zeros((256,3),np.uint8);C={1:(248,)*3,2:(248,96,0),3:(248,136,0),4:(248,176,0),5:(248,216,0),6:(248,248,0),12:(0,0,88),13:(24,56,168),14:(48,136,248),15:(112,232,200),18:(0,0,40),19:(96,0,144),20:(176,8,200),21:(248,16,248),28:(0,40,88),29:(0,96,80),30:(0,192,136),31:(128,248,160)}
    a[:]=90
    for i,c in C.items(): a[i]=c
    a[0]=0
    L=sorted(E8);S=Image.new('RGB',(3*390,2*390))
    for i,k in enumerate(L): S.paste(Image.fromarray(a[SH[k]]).resize((384,384),0),(i%3*390,i//3*390))
    S.paste(Image.fromarray(PAL[SH['EXE',0xb7b60]]).resize((384,384),0),(2*390,390)) if len(L)<6 else S.save('work/v/e2b.png');S.save('work/v/e2.png');print(len(L))
    Image.fromarray(PAL[SH['EXE',0xb7b60][28:64]]).resize((128*6,36*6),0).save('work/v/e3.png')
