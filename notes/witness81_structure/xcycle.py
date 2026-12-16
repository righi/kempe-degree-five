"""At each X state: cycle rank of every pair subgraph; the unique cycle vs the 6-ring of the edge z u_j. python -I xcycle.py"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import networkx as nx
from w81 import load, PAIRS
G, C = load(); H = G.copy(); H.remove_node(0)
St = {int(k): dict(zip(range(1, 81), s)) for k, s in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'states.json'))).items()}
for k in range(20):
    c = St[k]; out = []
    for pr in PAIRS:
        S = H.subgraph([x for x in H if c[x] in pr]); b1 = S.number_of_edges() - S.number_of_nodes() + nx.number_connected_components(S)
        if b1:
            cyc = sorted(x for e in nx.cycle_basis(S) for x in e)
            comp = [cc for cc in nx.connected_components(H.subgraph([x for x in H if c[x] not in pr])) if not cc & {1, 2, 3, 4, 5}]
            ring = sorted(set().union(*(set(G[x]) for x in comp[0])) - comp[0]) if comp else None
            out.append('%s b1=%d cycle %s enclosed %s ring==cycle %s' % (''.join(pr), b1, cyc, sorted(comp[0]) if comp else None, ring == cyc))
    print('t%d' % k, out if out else 'all forests')
