"""Shared loader for the 81-vertex witness (quick_dec15/r3_witness_m64.txt).
Graph, rotation system (networkx planar embedding), colourings, Kempe closure, R-cycle order."""
import os, sys
from collections import deque
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
WIT = os.path.join(HERE, '..', 'quick_dec15', 'r3_witness_m64.txt')
NAMES = {0: 'v'}
for i in range(5):
    NAMES[1 + i] = 'r%d' % i; NAMES[6 + i] = 'p%d' % i; NAMES[11 + i] = 'u%d' % i
NAMES[16] = 'z'


def load(path=WIT):
    E = []; C = []; n = None
    for l in open(path):
        p = l.split()
        if not p or p[0].startswith('#'): continue
        if p[0] == 'V': n = int(p[1])
        elif p[0] == 'E': E.append((int(p[1]), int(p[2])))
        elif p[0] == 'C': C.append((p[2], p[3]))
    G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(E)
    return G, C


def rotation(G):
    ok, emb = nx.check_planarity(G)
    assert ok
    return {x: list(emb.neighbors_cw_order(x)) for x in G}, emb


def canon(col, verts):
    """relabel colours by first occurrence along verts -> tuple over verts"""
    m = {}; out = []
    for x in verts:
        c = col[x]
        if c not in m: m[c] = 'abcd'[len(m)]
        out.append(m[c])
    return ''.join(out)


PAIRS = [('a', 'b'), ('c', 'd'), ('a', 'c'), ('b', 'd'), ('a', 'd'), ('b', 'c')]


def components(H, col, pair):
    """components of the subgraph of H induced by vertices coloured in pair"""
    S = [x for x in H if col[x] in pair]
    return [sorted(c) for c in nx.connected_components(H.subgraph(S))]


def switch(col, comp, pair):
    a, b = pair; new = dict(col)
    for x in comp: new[x] = b if col[x] == a else a
    return new


def kempe_class(H, col0):
    verts = sorted(H)
    key0 = canon(col0, verts)
    seen = {key0: dict(zip(verts, key0))}; q = deque([key0]); edges = []
    while q:
        k = q.popleft(); col = seen[k]
        for pr in PAIRS:
            for comp in components(H, col, pr):
                nk = canon(switch(col, comp, pr), verts)
                edges.append((k, pr, tuple(comp), nk))
                if nk not in seen:
                    seen[nk] = dict(zip(verts, nk)); q.append(nk)
    return seen, edges
