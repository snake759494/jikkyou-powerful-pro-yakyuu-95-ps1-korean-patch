"""아직 화면에서 못 본 글자 칸"""
import pickle,glob,collections
NM=pickle.load(open('work/covn.pkl','rb'));G=set()
for f in glob.glob('work/seen*.pkl'): G|=set(pickle.load(open(f,'rb')))
D=collections.defaultdict(list)
for i,n in NM.items():
    if i not in G: a,b,_,t=n.split(' ',3);D[a,b].append(t)
for k,v in D.items(): print(*k,' | '.join(v))
print(len(G&set(NM)),len(NM))
