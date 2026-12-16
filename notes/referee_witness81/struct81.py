"""Structure of the 81-vertex witness: degrees, Birkhoff diamonds, short separating cycles, a 4-colouring of G.
usage: python -I struct81.py <witness.txt>"""
import sys, itertools
import networkx as nx
E = [tuple(map(int, l.split()[1:3])) for l in open(sys.argv[1]) if l.startswith('E ')]
G = nx.Graph(E); n = G.number_of_nodes()
deg = dict(G.degree())
print('degree histogram', {d: list(deg.values()).count(d) for d in sorted(set(deg.values()))})
print('deg of 0..16:', [deg[i] for i in range(17)])
# Birkhoff diamond: edge xy, common nbrs a,b (two facial triangles), deg x=y=a=b=5,
# ring = the 6 outer neighbours, must be an induced 6-cycle (no chords) and distinct.
dia = []
for x, y in G.edges():
    if deg[x] != 5 or deg[y] != 5: continue
    com = [c for c in set(G[x]) & set(G[y])]
    for a, b in itertools.combinations(com, 2):
        if deg[a] == 5 and deg[b] == 5 and not G.has_edge(a, b):
            S = {x, y, a, b}
            ring = set().union(*(set(G[s]) for s in S)) - S
            ok = len(ring) == 6 and all(sum(1 for r in G[w] if r in ring) == 2 for w in ring)
            dia.append((tuple(sorted((x, y))), tuple(sorted((a, b))), len(ring), ok))
print('Birkhoff diamonds (axis xy, tips ab, ring size, ring induced 6-cycle):', len(dia))
for d in dia[:10]: print('  ', d)
# separating cycles of length <= 5 with >= 2 vertices on both sides (Tilley's internal 6-connectivity)
nontriv = set(); triv5 = 0
nodes = sorted(G)
# efficient: separators of size<=5 are vertex sets of separating cycles; enumerate cycles via DFS
def cycles_upto(L):
    out = set()
    for s in nodes:
        stack = [(s, [s])]
        while stack:
            u, p = stack.pop()
            for w in G[u]:
                if w == s and len(p) >= 3: out.add(frozenset(p))
                elif w > s and w not in p and len(p) < L: stack.append((w, p + [w]))
    return out
for C in cycles_upto(5):
    H = G.copy(); H.remove_nodes_from(C)
    comps = [len(c) for c in nx.connected_components(H)]
    if len(comps) >= 2:
        if sum(1 for c in comps if c >= 2) >= 2: nontriv.add(tuple(sorted(C)))
        else: triv5 += 1
print('separating cycles <=5: trivial (single vertex side):', triv5, ' nontrivial:', len(nontriv))
for C in sorted(nontriv)[:10]: print('  ', C)
# 4-colouring of G (DSATUR backtracking)
col = {}
order = sorted(G, key=lambda x: -deg[x])
def bt():
    un = [x for x in G if x not in col]
    if not un: return True
    x = max(un, key=lambda u: (len({col[w] for w in G[u] if w in col}), deg[u]))
    for c in range(4):
        if all(col.get(w) != c for w in G[x]):
            col[x] = c
            if bt(): return True
            del col[x]
    return False
sys.setrecursionlimit(10000)
print('G 4-colourable (found):', bt(), ''.join('abcd'[col[i]] for i in range(n)))
