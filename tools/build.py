"""한글판 만들기: python tools/build.py [xdelta]"""
import re,sys,os,struct,shutil,glob,pickle,hashlib,subprocess,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gfx2 import *
import text,roster,isow
from res import data,base,ents,dec,comp
from multiprocessing import Pool
SRC=glob.glob('Jikkyou*(Rev 1).bin')[0];NAME="Jikkyou Powerful Pro Yakyuu '95 (Korean)"
LBA={'EXE':2038,'D1':2465,'D2':2655,'D3':2889}
HI=0x801fe000
def pack4(a): return (a[:,0::2]|a[:,1::2]<<4).astype(np.uint8).tobytes()
def names():
    """이름 글꼴 448칸과 선수별 칸 번호"""
    im=np.zeros((448,16,16),np.uint8);idx={};n=0;use={}
    def add(k,ms):
        nonlocal n
        for m in ms: im[n][dil(m,False)]=2;im[n][m]=1;n+=1
        idx[k]=list(range(n-len(ms),n))
    n=0
    for t in range(14):
        for i in range(24):
            s=roster.R[t][i]
            if len(s)<=3:
                for c in s:
                    if c not in idx:
                        m=np.zeros((16,16),bool);q=px(c,14,fn=('11',0,0));m[2:2+q.shape[0],1:15]=q;add(c,[m])
            elif s not in idx:
                m=np.zeros((16,48),bool)
                for f in(('11',1,0),('11',0,0),('11C',1,0),('9',1,0),('9',0,0),('7',1,0),('7',0,0)):
                    if width(s,f[0],f[1],0)<=46: break
                q=px(s,46,fn=f);y=2+(12-q.shape[0])//2;m[y:y+q.shape[0],1:47]=q
                a=dil(m,False);z=np.where(a,2,0);z[m]=1
                for j in range(3): im[n+j]=z[:,j*16:j*16+16]
                idx[s]=[n,n+1,n+2];n+=3
    assert n<=448,n
    rec={}
    for t in range(14):
        for i in range(24):
            s=roster.R[t][i];v=idx[s] if len(s)>3 else [idx[c][0] for c in s]
            if len(v)==2: v=[v[0],v[1],0xffff]
            elif len(v)==1: v=[v[0],0xffff,0xffff]
            rec[roster.BASE[t]+28*i]=v
    pg=[]
    for p in range(7):           # 32워드x128 = 8x8칸
        a=np.zeros((128,128),np.uint8)
        for k in range(64):
            # 번호 i: x=(i&7), y=i>>3 (128 단위 쪽)
            a[(k>>3)*16:(k>>3)*16+16,(k&7)*16:(k&7)*16+16]=im[p*64+k]
        pg.append(pack4(a))
    print('이름칸',n);return pg,rec
CF='work/comp.pkl'
def _c(b): return comp(b)
def compall(B):
    C=pickle.load(open(CF,'rb')) if os.path.exists(CF) else {}
    h=lambda b:hashlib.md5(b).digest();L={h(b):b for b in B if h(b) not in C}
    if L:
        with Pool(4) as P: r=P.map(_c,list(L.values()),chunksize=2)
        for k,v in zip(L,r): assert dec(v,0)[0]==L[k];C[k]=v
        pickle.dump(C,open(CF,'wb'))
    return [C[h(b)] for b in B]
def module(n,img,names_=None):
    """압축 그림 전체를 다시 배치. img={ptr:바이트}"""
    d=bytearray(data(n));b=base(n);E={}
    for e in ents(n):
        if e[1]==10 and 0<=e[8]-b<len(d): E.setdefault(e[8],[]).append(e)
    ps=sorted(E);raw={};span={}
    for p in ps: r,q=dec(d,p-b);raw[p]=img.get(p,r);span[p]=(p-b,q);assert len(raw[p])==len(r),(n,hex(p))
    ex=[(k,v) for k,v in (names_ or [])]
    assert set(img)<=set(ps),n
    C=compall([raw[p] for p in ps]+[v for _,v in ex])
    J=[(p,c) for p,c in zip(ps,C)]+[(k,c) for (k,_),c in zip(ex,C[len(ps):])]
    seg=[]
    for p in ps:
        a,q=span[p];q=(q+3)&~3 if not any(d[q:(q+3)&~3]) else q
        if seg and seg[-1][1]==a: seg[-1][1]=q
        else: seg.append([a,q])
    for a,q in seg: d[a:q]=bytes(q-a)
    at={}
    if ps and ps[0]==b: J.sort(key=lambda t:t[0]!=ps[0])      # 모듈 첫 그림은 제자리
    head=J[:1] if ps and ps[0]==b else [];rest=sorted(J[len(head):],key=lambda t:-len(t[1]))
    extra=[]
    if names_: extra=[('list',bytes(8*16))]
    import random;R_=random.Random(1)
    for tr in range(3000):
        S2=[list(g) for g in seg];at={};pl=[];ok=True
        for k,c in head+rest+extra:
            for g in S2 if head and k==ps[0] else sorted(S2,key=lambda g:g[1]-g[0]):
                q=(g[0]+3)&~3
                if g[1]-q>=len(c): pl.append((q,c));at[k]=q+b;g[0]=q+len(c);break
            else: ok=False;break
        if ok: break
        rest=sorted(rest,key=lambda t:-len(t[1])*R_.uniform(.5,1.5))
    else: raise Exception(('자리 부족',n,sum(g[1]-g[0] for g in seg),sum(len(c) for _,c in J),len(ps)))
    for q,c in pl: d[q:q+len(c)]=c
    seg=S2
    for p in ps:
        for e in E[p]: struct.pack_into('<I',d,e[0]+12,at[p])
    print(n,'남은 자리',sum(g[1]-g[0] for g in seg));return d,at
def asm_hook(font):
    w=[0x00041202,0x2442ff60,0x2c430040,0x10600000,0x308300ff,   # srl v0,a0,8; addiu v0,-0xa0; sltiu v1,v0,0x40; beqz v1,orig; andi v1,a0,0xff
       0x2463ffc0,0x000211c0,0x00431021,0x00021940,0x00021040,0x00621023,   # addiu v1,-0x40; sll v0,7; addu v0,v0,v1; sll v1,v0,5; sll v0,v0,1; subu v0,v1,v0
       0x3c03801f,0x3463e080,0x03e00008,0x00431021]     # lui v1; ori v1; jr ra; addu v0,v0,v1
    w[3]|=len(w)-4;w+=[0x08000000|(0x800889c0>>2&0x3ffffff),0]
    c=struct.pack('<%dI'%len(w),*w);assert len(c)<=0x80;return c
def exe(img,recs,lst):
    d,_=module('EXE',img);b=base('EXE')
    def put(a,q): d[a-b:a-b+len(q)]=q
    for a,q in text.table().items(): put(a,q)
    for a,q in gfx3.TREC.items(): assert d[a-b:a-b+12].hex()==gfx3.TOLD[a];put(a,q)
    for a,v in recs.items(): put(a,struct.pack('<3H',*v))
    # 이름 글꼴 목록
    assert d[0x80013ce4-b:0x80013cec-b]==struct.pack('<2I',0x3c048013,0x2484bfc0)
    put(0x80013ce4,struct.pack('<2I',0x3c040000|(lst+0x8000)>>16,0x24840000|lst&0xffff))
    # 스택 꼭대기를 8KB 내림
    put(0x80013884,struct.pack('<4I',*[0x1fe000]*4)) if d[0x80013884-b:0x80013894-b]==struct.pack('<4I',*[0x200000]*4) else 1/0
    F=text.font();code=asm_hook(F)
    blob=code.ljust(0x80,b'\0')
    blob+=F;blob+=bytes(-len(blob)%4);assert len(blob)<=0x2000
    for c in(0x8004ae34,0x800790dc):
        assert struct.unpack_from('<I',d,c-b)[0]==0x0c000000|(0x800889c0>>2&0x3ffffff);put(c,struct.pack('<I',0x0c000000|(HI>>2&0x3ffffff)))
    end=0x80010000+0xae000;assert len(d)==0xae800
    src=end+0x40
    st=[0x3c080000|src>>16,0x35080000|src&0xffff,0x3c090000|HI>>16,0x35290000|HI&0xffff,0x250a0000|len(blob),  # t0,t1,t2=end
        0x8d0b0000,0x25080004,0xad2b0000,0x150afffc,0x25290004,0x08000000|(0x800137d8>>2&0x3ffffff),0]
    t=struct.pack('<%dI'%len(st),*st).ljust(0x40,b'\0')+blob;t+=bytes(-len(t)%2048);d+=t
    struct.pack_into('<I',d,0x10,end);struct.pack_into('<I',d,0x1c,0xae000+len(t));print('EXE',len(d),'글꼴',len(text.CODE));return d
def build(out=None):
    T=time.time();d1a();d1b();d1c();d1d();d2();d3();globals()['exe_gfx']();gfx3.d8();gfx3.title();gfx3.exe2()
    img={}
    for (n,p),a in SH.items():
        if n=='J': continue
        if (n,p) in gfx3.E8: img.setdefault(n,{})[p|0x80000000]=a.tobytes();continue
        assert a.max()<16;img.setdefault(n,{})[p|0x80000000]=pack4(a)
    CV=[];nm={}
    for i,(k,x,y,w,h,t) in enumerate(LOG):
        if k not in SH: continue
        bpp=8 if k in gfx3.E8 else 4;pp=k[1]|0x80000000
        for e in ents(k[0]):
            if e[8]==pp and e[1]==10: CV.append((i,bpp,e[3],e[4],SH[k][y:y+h,x:x+w].copy(),x,y));nm[i]='%s %x %d,%d %s'%(k[0],k[1],x,y,t)
    pickle.dump(CV,open('work/cov.pkl','wb'));pickle.dump(nm,open('work/covn.pkl','wb'));print('검사 칸',len(nm))
    pg,rec=names();fp=[0x801285e8,0x801292b8,0x80129fc4,0x8012ac88,0x8012b7a8]
    # 쪽 순서: (896,0)(896,128)(928,0)(928,128)(960,0)(960,128)(992,128)
    XY=[(896,0),(896,128),(928,0),(928,128),(960,0),(960,128),(992,128)]
    for p,q in zip(fp,pg): img['D1'][p]=q
    M={};M['D1'],at=module('D1',img['D1'],[('n5',pg[5]),('n6',pg[6])])
    L=b''.join(struct.pack('<BBHHHHHI',10,0,x,y,32,128,0,at[p]) for (x,y),p in zip(XY,fp+['n5','n6']))+b'\xff'+bytes(15)
    o=at['list']-base('D1');M['D1'][o:o+len(L)]=L
    for a,q in text.table_d1().items(): o=a-base('D1');assert len(q)==20;M['D1'][o:o+20]=q
    M['D2'],_=module('D2',img['D2']);M['D3'],_=module('D3',img['D3']);M['EXE']=exe(img['EXE'],rec,at['list'])
    for n in('D1','D2','D3'): assert len(M[n])==len(data(n))
    out=out or NAME;shutil.copyfile(SRC,out+'.bin')
    with open(out+'.bin','r+b') as f:
        for n,l in LBA.items(): isow.write(f,l,bytes(M[n]))
        import iso,gfx4;LGS=gfx4.make();DONE=[]
        for nm,l,sz,dl,dp in iso.Disc(SRC).walk():
            m=re.search(r'POW_LG(\d+)\.CPE',nm)
            if m and int(m[1]) in LGS: q=LGS[int(m[1])];assert len(q)==sz;isow.write(f,l,q);DONE.append(int(m[1]))
            if nm.endswith('POWERFUL.EXE'): isow.setrec(f,dl,dp,l,len(M['EXE']))
    assert sorted(DONE)==sorted(LGS)
    open(out+'.cue','w').write('FILE "%s.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'%os.path.basename(out));print('완료 %.0fs'%(time.time()-T))
import gfx2,gfx3;exe_gfx=gfx2.exe
if __name__=='__main__':
    build()
    if 'xdelta' in sys.argv:
        o=NAME+'.xdelta';subprocess.check_call(['./xdelta.exe','-e','-0','-S','none','-f','-s',SRC,NAME+'.bin',o]);print(os.path.getsize(o))
