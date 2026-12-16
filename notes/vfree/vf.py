# search non-planar colourable poles (2-switches of census snarks) for VIOLATION-FREE D-only Kempe components
import sys,random,networkx as nx
sys.path.insert(0,'.')
from v2 import comp_info
from pl import pentagons
from collections import Counter
lst=sys.argv[1]; ntr=int(sys.argv[2]); random.seed(int(sys.argv[3]))
lines=open('../edgeT/data/%s.g6'%lst).read().split()
stat=Counter(); found=0
for it in range(ntr):
    G=nx.from_graph6_bytes(random.choice(lines).encode())
    Ps=pentagons(G)
    if not Ps: continue
    Z=random.choice(Ps); Zs=set(Z)
    es=[e for e in G.edges() if not (set(e)&Zs)]
    (a,b),(c,d)=random.sample(es,2)
    if len({a,b,c,d})<4: continue
    if random.random()<.5: c,d=d,c
    if G.has_edge(a,c) or G.has_edge(b,d): continue
    H=G.copy(); H.remove_edge(a,b); H.remove_edge(c,d); H.add_edge(a,c); H.add_edge(b,d)
    if not nx.is_connected(H): continue
    if tuple(Z) not in [tuple(x) for x in pentagons(H)]: continue
    for sz,st,viol,sws in comp_info(H,Z):
        nv=sum(viol.values())
        tg=None
        stat[(sz,nv==0)]+=1
        if nv==0:
            found+=1; print('VIOLATION-FREE',nx.to_graph6_bytes(H,header=False).decode().strip(),Z,sz,flush=True)
print(sorted(stat.items(),key=str))
