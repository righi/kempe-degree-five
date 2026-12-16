import sys,random,networkx as nx
sys.path.insert(0,'.')
from v2 import *
lst=sys.argv[1]; k=int(sys.argv[2]); random.seed(int(sys.argv[3]))
lines=open('../edgeT/data/%s.g6'%lst).read().split()
idxs=random.sample(range(len(lines)),min(k,len(lines)))
pat=Counter()
for li in idxs:
    G=nx.from_graph6_bytes(lines[li].encode())
    for Z in pentagons(G):
        for sz,st,viol,sws in comp_info(G,Z):
            if sz!=10: continue
            lab=['-']*5
            for i,(t,h,mt,mh,mP) in st.items():
                x='t' if mt else 'h' if mh else 'P' if mP else '-'
                lab[t]=x if lab[t]=='-' else lab[t]+('' if x==lab[t] or x=='-' else x)
            # normalise rotation: minimal string
            cands=[''.join(lab[(s+t)%5] for t in range(5)) for s in range(5)]
            pat[min(cands)]+=1
for k2,v in sorted(pat.items()): print(v,k2)
