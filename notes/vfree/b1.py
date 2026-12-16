# global signed counts per tail layer
import sys,random,networkx as nx
sys.path.insert(0,'.')
from pl import *
from collections import Counter
from fractions import Fraction
def layer_stats(G,Z):
    N0,E,inc=build_pole(G,Z)
    S=pole_colourings(N0,E,inc)
    L={}
    for c in S:
        t=word_type(tuple(c[:5]))
        if t is None: continue
        cl=0; tot=0
        for a,b in PAIRS:
            cs=comps(E,inc,c,a,b); tot+=len(cs); cl+=sum(1 for x in cs if all(e>=5 for e in x))
        key=(t[0],t[1])
        d=L.setdefault(key,[0,0,Fraction(0),Counter()])
        d[0]+=1; d[1]+=(-1)**(tot%2); d[2]+=Fraction((-1)**(tot%2),2**cl); d[3][cl]+=1
    return L
if __name__=='__main__':
    lst=sys.argv[1]
    lines=open('../edgeT/data/%s.g6'%lst).read().split()
    if sys.argv[2]=='idx': idxs=[int(sys.argv[3])]; Zf=tuple(int(x) for x in sys.argv[4].split(','))
    else:
        random.seed(int(sys.argv[3])); idxs=random.sample(range(len(lines)),int(sys.argv[2])); Zf=None
    agg=Counter()
    for li in idxs:
        G=nx.from_graph6_bytes(lines[li].encode())
        Zs=[Zf] if Zf else pentagons(G)
        for Z in Zs:
            L=layer_stats(G,Z)
            if not L: continue
            row=[(k,v[0],v[1],str(v[2]),dict(v[3])) for k,v in sorted(L.items())]
            print(li,Z,row)
            for k,v in L.items(): agg[(v[0],v[1])]+=1
    print('agg (n_t,S_t):',sorted(agg.items()))
