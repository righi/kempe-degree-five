import sys
sys.path.insert(0,'.')
from wit import load
import networkx as nx
n,E,root,acol=load()
Gi=nx.Graph([(a,b) for a,b in E if a<n and b<n])
for T in [c for c in nx.enumerate_all_cliques(Gi) if len(c)==3]:
    Gi=nx.contracted_nodes(Gi,T[0],T[1],self_loops=False); Gi=nx.contracted_nodes(Gi,T[0],T[2],self_loops=False)
print('contracted internal graph: nodes',Gi.number_of_nodes(),'girth',nx.girth(Gi),'max deg',max(d for _,d in Gi.degree()))
from collections import Counter
cyc=Counter(len(c) for c in nx.simple_cycles(Gi,length_bound=5))
print('short cycles',dict(cyc))
