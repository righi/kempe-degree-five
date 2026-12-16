# size-10 components: where does the P-cycle C (closed M∪N cycle) sit relative to the open paths p1,p2 (N∪P) and q1,q2 (M∪P)?
import sys,random,networkx as nx
sys.path.insert(0,'.')
from v2 import *
from pl import build_pole
lst=sys.argv[1]; k=int(sys.argv[2]); random.seed(int(sys.argv[3]))
lines=open('../edgeT/data/%s.g6'%lst).read().split()
idxs=random.sample(range(len(lines)),min(k,len(lines)))
pat=Counter()
for li in idxs:
    G=nx.from_graph6_bytes(lines[li].encode())
    for Z in pentagons(G):
        N0,E,inc=build_pole(G,Z)
        S=None
        for sz,st,viol,sws in comp_info(G,Z):
            if sz!=10: continue
            from pl import pole_colourings
            if S is None: S=pole_colourings(N0,E,inc)
            lab=['-']*5
            for i,(t,h,mt,mh,mP) in st.items(): lab[t]='t' if mt else 'h' if mh else 'P' if mP else '-'
            for i,(t,h,mt,mh,mP) in st.items():
                if not mP: continue
                c=S[i]; tw=word_type(tuple(c[:5])); tail,head,maj=tw[1],tw[2],tw[3]; M=c[tail]; Nn=c[head]
                cs=comps(E,inc,c,*sorted((M,Nn)))
                C=[x for x in cs if all(e>=5 for e in x)][0]
                def paths(a,b):
                    return {tuple(sorted(e for e in x if e<5)):set(x) for x in comps(E,inc,c,*sorted((a,b))) if any(e<5 for e in x)}
                NP=paths(Nn,maj); MP=paths(M,maj)
                Cv=set(v for e in C for v in E[e])
                def touch(P): return tuple(sorted((k2,len(Cv & set(v for e in x for v in E[e]))>0) for k2,x in P.items()))
                rel=lambda k2:tuple(sorted(((s-tail)%5) for s in k2))
                tN=tuple(sorted((rel(k2),b) for k2,b in touch(NP))); tM=tuple(sorted((rel(k2),b) for k2,b in touch(MP)))
                nb=''.join(lab[(tail+d)%5] for d in range(5))
                pat[(nb,'NP',tN,'MP',tM)]+=1
for k2,v in sorted(pat.items(),key=str): print(v,k2)
