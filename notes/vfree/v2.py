# structure of small components (size 10, 20) in snark poles and fakes
import sys,networkx as nx,random
sys.path.insert(0,'.')
from pl import *
from collections import Counter
def comp_info(G,Z):
    S,info,sw,E=analyse_pole(G,Z)
    N=max(max(e) for e in E)+1; inc=[[] for _ in range(N)]
    for k,(a,b) in enumerate(E): inc[a].append(k); inc[b].append(k)
    par=list(range(len(S)))
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for (i,j,*_) in sw: par[f(i)]=f(j)
    comp={}
    for i in range(len(S)): comp.setdefault(f(i),[]).append(i)
    out=[]
    for r,mem in comp.items():
        if any(info[i][0] is None or info[i][0][0]!='D' for i in mem): continue
        st={}
        for i in mem:
            c=S[i]; t,tail,head,maj=info[i][0]; M=c[tail]; Nn=c[head]
            def ncl(a,b): return sum(1 for cc in comps(E,inc,c,a,b) if all(e>=5 for e in cc))
            mt=ncl(*sorted((Nn,maj))); mh=ncl(*sorted((M,maj))); mP=ncl(*sorted((M,Nn)))
            st[i]=(tail,info[i][1],mt,mh,mP)
        viol=Counter((k,L) for (i,j,k,v,L,*_) in sw if f(i)==r and v)
        out.append((len(mem),st,viol,[x for x in sw if f(x[0])==r]))
    return out
if __name__=='__main__':
    lst=sys.argv[1]; k=int(sys.argv[2]); random.seed(int(sys.argv[3])); want=int(sys.argv[4])
    if lst=='fake':
        L=[l.split() for l in open('../fake/hits/all_hits.txt') if l.strip()]
        items=[(nx.from_graph6_bytes(x[0].encode()),[tuple(int(y) for y in x[1:6])]) for x in L]
    else:
        lines=open('../edgeT/data/%s.g6'%lst).read().split()
        idxs=random.sample(range(len(lines)),min(k,len(lines)))
        items=[]
        for li in idxs:
            G=nx.from_graph6_bytes(lines[li].encode()); items.append((G,pentagons(G)))
    pat=Counter()
    for G,Zs in items:
        for Z in Zs:
            for sz,st,viol,sws in comp_info(G,Z):
                if sz!=want: continue
                lay={}
                for i,(t,h,mt,mh,mP) in st.items(): lay.setdefault(t,[]).append((h,mt,mh,mP))
                key=tuple(tuple(sorted(lay.get(t,[]))) for t in range(5))
                # pentagram labels h per layer if graded
                hl=[ {x[0] for x in lay.get(t,[])} for t in range(5)]
                mono=sum(1 for t in range(5) if len(hl[t])==1 and hl[t]==hl[(t+2)%5])
                RK=set(range(5))
                for (kk,LL) in viol: RK-=set(LL)
                pat[(tuple(sorted(Counter(x[1:] for l in lay.values() for x in l).items())),'mono',mono,'R',len(RK))]+=1
    for k2,v in sorted(pat.items(),key=str): print(v,k2)
