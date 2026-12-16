# do all closed bicoloured cycles occurring in a component have the same edge set (size 10)? distribution for size 20
import sys,random,networkx as nx
sys.path.insert(0,'.')
from pl import *
from collections import Counter
lst=sys.argv[1]; k=int(sys.argv[2]); random.seed(int(sys.argv[3]))
lines=open('../edgeT/data/%s.g6'%lst).read().split()
idxs=random.sample(range(len(lines)),min(k,len(lines)))
pat=Counter()
for li in idxs:
    G=nx.from_graph6_bytes(lines[li].encode())
    for Z in pentagons(G):
        S,info,sw,E=analyse_pole(G,Z)
        if not S: continue
        N0=max(max(e) for e in E)+1; inc=[[] for _ in range(N0)]
        for q,(a,b) in enumerate(E): inc[a].append(q); inc[b].append(q)
        par=list(range(len(S)))
        def f(x):
            while par[x]!=x: par[x]=par[par[x]]; x=par[x]
            return x
        for (i,j,*_) in sw: par[f(i)]=f(j)
        comp={}
        for i in range(len(S)): comp.setdefault(f(i),[]).append(i)
        for r,mem in comp.items():
            cyc=set(); per=Counter()
            for i in mem:
                n=0
                for a,b in PAIRS:
                    for x in comps(E,inc,S[i],a,b):
                        if all(e>=5 for e in x): cyc.add(frozenset(x)); n+=1
                per[n]+=1
            pat[(len(mem),len(cyc),tuple(sorted(per.items())))]+=1
for k2,v in sorted(pat.items()): print(v,k2)
