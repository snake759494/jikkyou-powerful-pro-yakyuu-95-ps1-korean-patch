"""그림 글자 다시 그리기 엔진: 원본 칸을 재서 지우고 같은 자리·크기에 한글"""
import sys,os,glob,collections;sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT)
from big_view import get,PAL
FN={k:glob.glob(f'NanumSquareNeo*{k}*.ttf')[0] for k in('eHv','dEb','cBd','bRg')}
SZ={'7':('Galmuri7',8),'9':('Galmuri9',10),'11':('Galmuri11',12),'11B':('Galmuri11-Bold',12),'11C':('Galmuri11-Condensed',12),'14':('Galmuri14',15)}
_f={}
def ft(p,s):
    if (p,s) not in _f: _f[p,s]=ImageFont.truetype(p,s)
    return _f[p,s]
def body(f):
    if ('b',f) not in _f:
        F=ft(FN[f],160);bs=[F.getbbox(c,anchor='ls') for c in '홈뽑를빼많'];_f['b',f]=(F,min(b[1] for b in bs),max(b[3] for b in bs))
    return _f['b',f]
def glyph(c,w,h,f,th):
    F,t,b=body(f);x0,y0,x1,y1=F.getbbox(c,anchor='ls')
    t2,b2=(t,b) if '가'<=c<='힣' or c in '.,-·~' else (y0,y1)
    if y1<=y0: return np.zeros((h,w),bool)
    im=Image.new('L',(x1-x0,b2-t2));ImageDraw.Draw(im).text((-x0,-t2),c,font=F,fill=255,anchor='ls')
    return np.array(im.resize((w,h),Image.BOX))>=255*th
def big(s,w,h,f='eHv',gap=2,maxr=1.12,th=.4,sp=.4):
    F,t,b=body(f);k=h/(b-t);ws=[]
    for c in s:
        x0,_,x1,_=F.getbbox(c,anchor='ls');ws.append(sp*h if c==' ' else (x1-x0)*k)
    g=gap*(len(s)-1);r=min((w-g)/sum(ws),maxr);W=[max(2,int(round(q*r))) for q in ws]
    while sum(W)+g>w: W[W.index(max(W))]-=1
    m=np.zeros((h,w),bool);x=(w-sum(W)-g)//2
    for c,q in zip(s,W):
        if c!=' ': m[:,x:x+q]|=glyph(c,q,h,f,th)
        x+=q+gap
    return m
def gl(c,fn):
    k=('g',c,fn)
    if k not in _f:
        n,z=SZ[fn];im=Image.new('L',(40,40));d=ImageDraw.Draw(im);d.fontmode='1';d.text((8,28),c,font=ft('tools/'+n+'.ttf',z),fill=255,anchor='ls');g=np.array(im)>127;ys,xs=np.where(g)
        _f[k]=(np.zeros((0,3),bool),0) if not len(ys) else (g[ys.min():ys.max()+1,xs.min():xs.max()+1],28-ys.min())
    return _f[k]
def width(s,fn,gap,sp): return sum(sp if c==' ' else gl(c,fn)[0].shape[1] for c in s)+gap*(len(s)-1)
ASC={'7':7,'9':9,'11':10,'11B':10,'11C':10,'14':14}   # 기준선 위 높이
DSC={'7':1,'9':1,'11':1,'11B':1,'11C':1,'14':2}
FITS={12:(('11',2,5),('11',1,4),('11',1,3),('11C',2,3),('11C',1,3),('11C',1,2),('9',1,3),('9',1,2),('9',0,2),('7',1,2),('7',0,1),('7',-1,0)),10:(('9',2,4),('9',1,3),('9',1,2),('9',0,2),('7',1,2),('7',0,1),('7',-1,0)),8:(('7',1,3),('7',1,2),('7',0,2),('7',0,1),('7',-1,0))}
def px(s,W,hh=12,fn=None,al='c'):
    """픽셀 글꼴 한 줄 마스크 (높이=글꼴 몸통)"""
    for q in ([fn] if fn else FITS[hh]):
        f,gap,sp=q
        if width(s,f,gap,sp)<=W: break
    else: raise Exception(('폭 초과',s,W))
    H=ASC[f]+DSC[f]+1;m=np.zeros((H+2,W),bool);t=width(s,f,gap,sp);x={'c':(W-t)//2,'l':0,'r':W-t}[al]
    for c in s:
        if c==' ': x+=sp+gap;continue
        g,a=gl(c,f);y=ASC[f]+1-a;assert y>=0 and y+g.shape[0]<=H+2,(c,f,y,g.shape);m[y:y+g.shape[0],x:x+g.shape[1]]|=g;x+=g.shape[1]+gap
    ys=np.where(m.any(1))[0];lo,hi=ys.min(),max(ys.max()+1,ys.min()+1);return m[lo:hi]
def sh(m,dx,dy):
    H,W=m.shape;o=np.zeros_like(m);o[max(dy,0):H+min(dy,0),max(dx,0):W+min(dx,0)]=m[max(-dy,0):H-max(dy,0),max(-dx,0):W-max(dx,0)];return o
N4=((1,0),(-1,0),(0,1),(0,-1));N8=N4+((1,1),(1,-1),(-1,1),(-1,-1))
def dil(m,diag=True):
    o=m.copy()
    for d in (N8 if diag else N4): o|=sh(m,*d)
    return o
def ero(m): 
    o=m.copy()
    for d in N4: o&=sh(m,*d)
    return o
def core(im,m,c):
    """c=(바깥,몸,안,심,반짝) 층 채움"""
    lf,rt,up,dn=sh(m,1,0),sh(m,-1,0),sh(m,0,1),sh(m,0,-1)
    im[m]=c[1];im[m&((~dn&up)|(~rt&lf))]=c[0]
    e=m&lf&up;e2=e&sh(m,1,1)&rt;im[e2&dn]=c[2];ee=ero(m);im[ero(ee)]=c[3];im[m&~up&(sh(m,0,-2))]=c[2]
    im[m&~up&~lf&dn&sh(m,0,-2)&sh(m,-1,0)]=c[4]
def rows(im,m,tab,hi=None):
    ys=np.where(m.any(1))[0]
    if not len(ys): return
    a,b=ys.min(),ys.max()+1
    for y in range(a,b): im[y][m[y]]=tab[min(len(tab)-1,(y-a)*len(tab)//max(1,b-a))]
    if hi is not None: im[m&~sh(m,0,1)&~sh(m,1,0)&sh(m,0,-1)]=hi
# 양식: (바깥선, 채움, 그림자)
ST={'B':dict(fill={8,9,10,11},ol=7,core=(8,9,10,11,1),sd=(12,13)),
 'R':dict(fill={3,4,5,6},ol=2,core=(3,4,5,6,1),sd=(12,13)),
 'C':dict(fill={8,9,7},ol=6,core=(7,8,8,9,1),sd=(12,13)),
 'G':dict(fill={3,4,5,6},ol=2,rows=(6,6,6,5,5,5,5,4,4,4,3,3),sd=(12,13),px=1),
 'T':dict(fill={3,4,5,6},ol=12,rows=(6,6,6,5,5,5,4,4,4,3,3,2),hi=1,sd=(13,),px=1),
 'W':dict(fill={1},ol=2,flat=1,px=1),'K':dict(fill={1},ol=12,flat=1,sd=(13,),px=1),
 'P':dict(fill={8,9,10,11},ol=7,rows=(11,11,10,10,9,9,9,8),px=1),
 'F':dict(fill={1},ol=15,flat=1),
 'S':dict(fill={1,6,7,8,9},ol=15,colsw=(8,7,6,1,6,7,8),px=1)}
def paint(im,m,S,ok=None):
    st=ST[S] if isinstance(S,str) else S;a=(m|sh(m,1,0)|sh(m,0,1)|sh(m,1,1)) if st.get('only') else dil(m,st.get('diag',not st.get('px') or S in('G','W','P') ));H,W=m.shape;b=a
    for c in st.get('sd',()):
        n=(sh(b,1,1)|sh(b,1,0)|sh(b,0,1))&~b
        z=n&(im==14 if st.get('on14',1) else True);im[z]=c;b=b|n
    im[a]=st['ol']
    if 'core' in st:
        c=st['core'];ys=np.where(m.any(1))[0];core(im,m,(c[1],c[2],c[2],c[3],c[4]) if len(ys) and ys.max()-ys.min()<18 and S in('B','R') else c)
    elif 'rows' in st: rows(im,m,st['rows'],st.get('hi'))
    elif 'colsw' in st:
        t=st['colsw'];xs=np.where(m.any(0))[0]
        for x in range(xs.min(),xs.max()+1): im[:,x][m[:,x]]=t[(x-xs.min())*len(t)//(xs.max()+1-xs.min())]
    else: im[m]=st['flat']
    return im
SH={};OR={}
def sheet(k):
    n,p=k
    if k not in SH:
        im,_=get(n,p);SH[k]=im.copy();OR[k]=im.copy()
    return SH[k]
def model(o,T):
    """틀 되살리기: 글자(T)를 뺀 행·열의 대표색"""
    H,W=o.shape;im=o.copy();mc=lambda v:collections.Counter(v.tolist()).most_common(1)[0] if len(v) else (None,0)
    bg=mc(o[~T])[0];rm=[];cm=[]
    for y in range(H):
        c,n=mc(o[y][~T[y]]);rm.append(c if c is not None else bg)
    for x in range(W):
        v=o[1:H-1,x][~T[1:H-1,x]];c,n=mc(v);cm.append(c if c is not None and c!=bg and n>=max(3,len(v)*.75) else bg)
    for y,x in zip(*np.where(T)): im[y,x]=rm[y] if rm[y]!=bg else cm[x]
    return im
def erase(o,cols,grow=2,shadow=True):
    t=np.isin(o,list(cols));T=t.copy()
    a=dil(t)
    if shadow:
        for _ in range(grow): a=a|sh(a,1,1)|sh(a,1,0)|sh(a,0,1)
        T|=a&np.isin(o,(12,13))
    elif grow: T|=a&np.isin(o,list(cols))
    return model(o,T)
LOG=[]
def R(k,x,y,w,h,*items,cols=None,er=True,shadow=True,grow=2,bg=None):
    """items: (양식, 글[, 상자 x,y,w,h | None[, 옵션]])"""
    A=sheet(k);o=OR[k][y:y+h,x:x+w];im=A[y:y+h,x:x+w].copy()
    if cols is None:
        cols=set(range(1,12))
    if er is True:
        im=erase(im,cols-{1} if False else cols,grow,shadow)
        if im.shape[0]>2 and o[0,0]==1 and (o[0]==15).sum()>w*.4: im[0,0]=1
        if o[0,0]==1:im[0,0]=1
        for yy,xx in zip(*np.where((o==1))):      # 칸 모서리의 흰 점
            if yy==0 and xx and o[0,xx-1] in(13,14,15) and (xx+1<w and o[0,xx+1]==15) and h>4 and o[1,xx]==13: im[yy,xx]=1
    elif er is not False: im=er(im)
    for it in items:
        S,s=it[0],it[1];bx=it[2] if len(it)>2 else None;op=dict(it[3]) if len(it)>3 else {}
        st=ST[S] if isinstance(S,str) else S
        if bx is None:
            f=np.isin(o,list(st['fill']))
            if S=='R' : f&=~np.isin(o,(7,8,9,10,11))
            ys,xs=np.where(f);assert len(ys),(k,s);bx=(xs.min(),ys.min(),xs.max()+1-xs.min(),ys.max()+1-ys.min())
        bx_,by,bw,bh=bx;m=np.zeros((h,w),bool)
        if st.get('px') or 'fn' in op:
            hh=op.pop('hh',12 if bh>=9 or h>=14 else 10 if bh>=8 else 8);al=op.pop('al','c');lim=op.pop('lim',2);fn=op.pop('fn',None);dy=op.pop('dy',0)
            try: q=px(s,bw,hh,fn,al);X=bx_
            except Exception:
                lim=lim if w!=24 else 0;W2=w-2*lim;q=px(s,W2,hh,fn,al);X=lim
            t=q.shape[0];Y=by+(bh-t+1)//2+dy;Y=min(max(Y,1),h-1-t-(1 if h>=14 and o[-1,min(3,w-1)] in(12,13) else 0));m[Y:Y+t,X:X+q.shape[1]]=q[:h-Y]
        else:
            if bh<20 and 'f' not in op: op={'f':'cBd','th':.42,'gap':1 if bw<48 or len(s)>3 else 2,**op}
            m[by:by+bh,bx_:bx_+bw]=big(s,bw,bh,**op)
        im=paint(im,m,S)
    A[y:y+h,x:x+w]=im;LOG.append((k,x,y,w,h,'/'.join(i[1] for i in items)));return im
def cells(k,y,xs,s,S='G',w=16,h=16,**kw):
    """16칸 한 글자씩"""
    for x,c in zip(xs,s):
        if c!=' ': R(k,x,y,w,h,(S,c,(1,1,w-2,h-3 if h>14 else h-2),kw))
def pal(im): return PAL[im]
def show(ks,out,S=3,C=2):
    ims=[]
    for k in ks:
        a=np.hstack([OR[k],np.zeros((OR[k].shape[0],4),np.uint8),SH[k]]);ims.append((k,Image.fromarray(PAL[a]).resize((a.shape[1]*S,a.shape[0]*S),0)))
    W=max(i.width for _,i in ims)+8;H=max(i.height for _,i in ims)+14;R_=-(-len(ims)//C);M=Image.new('RGB',(W*C,H*R_));D=ImageDraw.Draw(M)
    for n,(k,i) in enumerate(ims): M.paste(i,(n%C*W,n//C*H+12));D.text((n%C*W,n//C*H),'%s %x'%k,fill=(255,255,0))
    M.save('work/v/%s.png'%out)
def rowcol(o,skip):
    r=[]
    for y in range(o.shape[0]):
        v=o[y][~np.isin(o[y],list(skip))];r.append(collections.Counter(v.tolist()).most_common(1)[0][0] if len(v) else None)
    ys=[i for i,c in enumerate(r) if c is not None]
    return [r[min(ys,key=lambda i:abs(i-y))] for y in range(len(r))]
def title(k,x,y,w,h,items,ol=(),hi=None,lo=None,skip=(0,),bg=0,f='eHv',th=.45,gap=2,maxr=1.12,noerase=False,rows_=None):
    """행별 색띠 큰 제목. items=(글,bx,by,bw,bh[,색을 잴 x0,x1])"""
    A=sheet(k);o=OR[k][y:y+h,x:x+w];im=A[y:y+h,x:x+w].copy()
    if callable(bg): im=bg(im)
    elif bg is not None: im[:]=bg
    M=np.zeros((h,w),bool);F=np.zeros((h,w),np.uint8)
    for it in items:
        s,bx,by,bw,bh=it[:5];x0,x1=it[5:7] if len(it)>5 else (0,w);rc=rows_ or rowcol(o[:,x0:x1],skip);m=np.zeros((h,w),bool);m[by:by+bh,bx:bx+bw]=big(s,bw,bh,f,gap,maxr,th)
        for yy in range(h): F[yy][m[yy]]=rc[yy]
        M|=m
    b=M;L=[]
    for c,kind in ol:
        n={'8':lambda:dil(b),'4':lambda:dil(b,False),'s':lambda:b|sh(b,1,1)|sh(b,1,0)|sh(b,0,1)}[kind]();L.append((n&~b,c));b=n
    for n,c in reversed(L): im[n]=c
    im[M]=F[M]
    if lo is not None: im[M&(~sh(M,-1,0)|~sh(M,0,-1))]=lo
    if hi is not None: im[M&(~sh(M,1,0)|~sh(M,0,1))]=hi
    A[y:y+h,x:x+w]=im;LOG.append((k,x,y,w,h,'/'.join(i[0] for i in items)));return im
def layer(k,x,y,w,h,items,tab=(3,4,5),ol=((2,'8'),(2,'8')),bg=0,**kw):
    """테두리가 층층이 있는 큰 제목"""
    A=sheet(k);m=np.zeros((h,w),bool);kw={'f':'eHv','th':.45,**kw}
    for s,bx,by,bw,bh in items: m[by:by+bh,bx:bx+bw]|=big(s,bw,bh,**kw)
    im=np.full((h,w),bg,np.uint8);b=dil(m);b1=b;L=[]
    for c,_ in ol: n=dil(b);L.append((n&~b,c));b=n
    for n,c in L: im[n]=c
    im[b1]=tab[0];im[m]=tab[1];e=ero(m);im[e|(m&sh(m,1,0)&sh(m,-1,0))|(m&sh(m,0,1)&sh(m,0,-1))]=tab[2]
    A[y:y+h,x:x+w]=im;LOG.append((k,x,y,w,h,'/'.join(i[0] for i in items)));return im
class Join:
    """여러 칸으로 나뉜 그림을 붙여서 그리고 되돌림. parts=(칸,x,y,w,h, 붙일 X,Y)"""
    def __init__(s,W,H,parts):
        s.p=parts;s.k=('J',len(SH));a=np.zeros((H,W),np.uint8);b=a.copy()
        for k,x,y,w,h,X,Y in parts: sheet(k);a[Y:Y+h,X:X+w]=OR[k][y:y+h,x:x+w];b[Y:Y+h,X:X+w]=SH[k][y:y+h,x:x+w]
        OR[s.k]=a;SH[s.k]=b
    def __enter__(s): return s.k
    def __exit__(s,*a):
        for k,x,y,w,h,X,Y in s.p: SH[k][y:y+h,x:x+w]=SH[s.k][Y:Y+h,X:X+w]
        del SH[s.k],OR[s.k]
def inpaint(o,T,rnd=False):
    im=o.copy();H,W=o.shape;R_=np.random.RandomState(5);src=o[~T]
    for y,x in zip(*np.where(T)):
        if rnd: im[y,x]=src[R_.randint(len(src))];continue
        for d in range(1,W):
            c=[xx for xx in(x-d,x+d) if 0<=xx<W and not T[y,xx]]
            if c: im[y,x]=o[y,c[0]];break
    return im
