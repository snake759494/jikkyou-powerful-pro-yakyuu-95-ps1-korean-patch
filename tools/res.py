"""이미지 자원 목록: 업로드 표 {u8 종류,u8 k,u16 x,y,w,h,pad?,u32 ptr} 와 압축"""
import struct,glob,os,sys
F={'EXE':('work/f/POWERFUL.EXE',0x80010000-0x800),'D1':('work/f/POW_D1.CPE',0x80118800),'D2':('work/f/POW_D2.CPE',0x80118800),'D3':('work/f/POW_D3.CPE',0x8018d800)}
for i in range(1,12): F['LG%d'%i]=('work/f/POW_LG%d.CPE'%i,0x8018d800)
def data(n): return open(F[n][0],'rb').read()
def base(n): return F[n][1]
def dec(d,p,lim=1<<20):
    o=bytearray();n=len(d)
    while True:
        c=d[p];p+=1
        for k in range(8):
            b=d[p]
            if not c>>k&1: o.append(b);p+=1;continue
            if b==0xff: return bytes(o),p+1
            if b<0x80:
                a=d[p+1]|(b&3)<<8;p+=2;l=(b>>2)+3
                assert 0<a<=len(o)
                for _ in range(l): o.append(o[-a])
            elif b<0xc0:
                a=(b&15)+1;l=(b>>4)-6;p+=1
                assert a<=len(o)
                for _ in range(l): o.append(o[-a])
            else:
                p+=1;l=b-0xb8;o+=d[p:p+l];p+=l
            if len(o)>lim: raise ValueError
def comp(s):
    """최적 파싱(뒤에서 앞으로 DP) 압축. 원본 디코더: 거리 최대 1023, 길이 3~34 / 거리1~16 길이2~5 / 생짜 8~70"""
    n=len(s);INF=1<<30;H={};best=[None]*n
    import bisect
    pos={}
    for i in range(n-1):
        k=s[i:i+2];pos.setdefault(k,[]).append(i)
    cost=[0]*(n+1);ch=[None]*n
    lit=9
    for i in range(n-1,-1,-1):
        c=cost[i+1]+9;m=(0,1,0)
        P=pos.get(s[i:i+2])
        if P:
            j=bisect.bisect_left(P,i)-1;bl=1;t=0
            while j>=0 and i-P[j]<=1023 and t<64:
                q=P[j];j-=1;t+=1
                l=2;mx=min(34,n-i)
                while l<mx and s[q+l]==s[i+l]: l+=1
                a=i-q
                if a<=16:
                    for L in range(2,min(l,5)+1):
                        v=cost[i+L]+9
                        if v<c: c=v;m=(1,L,a)
                if l>bl and l>=3:
                    for L in range(max(3,bl+1),l+1):
                        v=cost[i+L]+17
                        if v<c: c=v;m=(2,L,a)
                    bl=l
                    if l>=34: break
        for L in (8,12,16,24,32,48,64,70):
            if i+L<=n and cost[i+L]+9+8*L<c: c=cost[i+L]+9+8*L;m=(3,L,0)
        cost[i]=c;ch[i]=m
    o=bytearray();i=0;fl=None;k=8
    def bit(b):
        nonlocal fl,k
        if k==8: fl=len(o);o.append(0);k=0
        o[fl]|=b<<k;k+=1
    while i<n:
        t,L,a=ch[i]
        if t==0: bit(0);o.append(s[i])
        elif t==1: bit(1);o.append((L+6)<<4|(a-1))
        elif t==2: bit(1);o+=bytes([(L-3)<<2|a>>8,a&255])
        else: bit(1);o.append(L+0xb8);o+=s[i:i+L]
        i+=L
    bit(1);o.append(255);return bytes(o)
def u16(d,o): return d[o]|d[o+1]<<8
def ents(n):
    """모듈 n 안의 모든 표 항목: (표 위치, 종류, x,y,w,h, ptr)"""
    d=data(n);b=base(n);r=[]
    for o in range(0x800 if n=='EXE' else 0,len(d)-16,4):
        t=d[o]
        if t not in(0,9,10) : continue
        x,y,w,h,z=struct.unpack_from('<5H',d,o+2);p=struct.unpack_from('<I',d,o+12)[0]
        if not(0<w<=1024 and 0<h<=512 and x+w<=1024 and y+h<=512 and 0x80010000<=p<0x80200000): continue
        if t==0 and d[o+1]>9 or z>0x10 and 0: continue
        r.append((o,t,d[o+1],x,y,w,h,z,p))
    return r
if __name__=='__main__':
    for n in F:
        r=ents(n);print(n,len(r),{t:sum(e[1]==t for e in r) for t in(0,9,10)},{e[7] for e in r} if len({e[7] for e in r})<9 else 'z')
        for e in r[:4]: print('  ',hex(e[0]+base(n)),e[1:8],hex(e[8]))
