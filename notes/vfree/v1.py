# D-only Kempe components of the 85 non-planar colourable 'fake' poles: violation counts, tail-grading
import sys,networkx as nx
sys.path.insert(0,'.')
from pl import *
from collections import Counter
lines=[l.split() for l in open('../fake/hits/all_hits.txt') if l.strip()]
tot=Counter()
for li,L in enumerate(lines):
    G=nx.from_graph6_bytes(L[0].encode()); Z=tuple(int(x) for x in L[1:6])
    S,info,sw,E=analyse_pole(G,Z)
    par=list(range(len(S)))
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    # all switches incl from A states: need A-state switches too for component; approximate: D-state switches suffice to join A to D? A-only parts irrelevant
    for (i,j,*_) in sw: par[f(i)]=f(j)
    comp={}
    for i in range(len(S)): comp.setdefault(f(i),[]).append(i)
    for r,mem in comp.items():
        if any(info[i][0] is None or info[i][0][0]!='D' for i in mem): continue
        # D-only: check all neighbours D
        nv=sum(v for (i,j,k,v,*_) in sw if f(i)==r)
        kinds=Counter(k for (i,j,k,v,*_) in sw if f(i)==r and v)
        tg=all(len({info[i][1] for i in mem if info[i][0][1]==t})<=1 for t in range(5))
        layer=Counter(info[i][0][1] for i in mem)
        print(li,len(S),'Dcomp',len(mem),'viol',nv,dict(kinds),'tailgraded',tg,'layers',sorted(layer.values()))
        tot[(len(mem),nv>0,tg)]+=1
print(tot)
