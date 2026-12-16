"""Referee check (tasks A, B): dual boundaries of Kempe chains that miss the ring.
usage: python -I dual_boundary.py ANC_DIR
(A) builds the review's concentric 4-cycle example and its degree-5 variant, checks that they are
    simple plane triangulations with proper colourings, and counts the components of the dual cut.
(B) for witness67/81/87: every Kempe chain missing the ring, in every member of the class of 20
    (labelled closure, all 480), is an induced tree, K-S is connected, and the dual cut is ONE cycle.
"""
import sys, itertools
from collections import deque
import networkx as nx

def dual_components(adj, S):
    """faces of a triangulation at a cut edge ab = the triangles abc, c a common neighbour.
    returns (#components of the dual cut graph, all dual vertices of degree 2?)"""
    S = set(S); D = nx.MultiGraph()
    for a in S:
        for b in adj[a]:
            if b in S: continue
            com = adj[a] & adj[b]
            assert len(com) == 2, ('edge not in exactly two triangles', a, b, com)
            f1, f2 = [frozenset((a, b, c)) for c in com]
            D.add_edge(f1, f2)
    return nx.number_connected_components(D), all(d == 2 for _, d in D.degree())

def comps_without(adj, S, drop):
    H = nx.Graph(); H.add_nodes_from(x for x in adj if x not in S and x not in drop)
    H.add_edges_from((a, b) for a in H for b in adj[a] if b in H)
    return nx.number_connected_components(H)

# ---------------- (A) the concentric example ----------------
def toy(deg5):
    E = []
    X = ['x0', 'x1', 'x2', 'x3']; Y = ['y0', 'y1', 'y2', 'y3']
    for i in range(4):
        E += [(X[i], X[(i+1) % 4]), (Y[i], Y[(i+1) % 4]), (X[i], Y[i]), (X[i], Y[(i+1) % 4]), ('h', X[i]), ('v', Y[i])]
    col = {'x0': 'a', 'x1': 'b', 'x2': 'a', 'x3': 'b', 'y0': 'c', 'y1': 'd', 'y2': 'c', 'y3': 'd', 'h': 'c'}
    if deg5:
        E += [('w', 'v'), ('w', 'y0'), ('w', 'y1')]; col['w'] = 'a'
    G = nx.Graph(E)
    n = G.number_of_nodes()
    planar = nx.check_planarity(G)[0]
    print('  n=%d m=%d (3n-6=%d) planar=%s simple=True -> %s' % (n, G.number_of_edges(), 3*n-6, planar,
          'maximal planar = simple plane triangulation' if planar and G.number_of_edges() == 3*n-6 else 'NOT a triangulation'))
    ring = set(G['v'])
    print('  deg v =', len(ring), 'ring', sorted(ring))
    proper = all(col[a] != col[b] for a, b in G.edges if 'v' not in (a, b))
    print('  colouring of G-v proper:', proper)
    adj = {x: set(G[x]) for x in G}
    K = G.subgraph([x for x in G if x != 'v'])
    sub = K.subgraph([x for x in K if col[x] in 'ab'])
    for C in nx.connected_components(sub):
        miss = not (C & ring)
        # faces: in the deg-5 variant y0y1 has 3 common neighbours, but no cut edge is y0y1
        nd, two = dual_components(adj, C)
        print('  ab-chain', sorted(C), 'misses ring:', miss, '| components of K-S:', comps_without(adj, C, {'v'}),
              '| dual cut: %d edges, %d component(s), 2-regular %s' % (sum(1 for a in C for b in adj[a] if b not in C), nd, two))
    sep_tri = [t for t in itertools.combinations(G, 3) if all(G.has_edge(*p) for p in itertools.combinations(t, 2))
               and nx.number_connected_components(G.subgraph(set(G) - set(t))) > 1]
    print('  separating triangles:', len(sep_tri), ' min degree:', min(d for _, d in G.degree()))

print('(A) concentric example, degree-4 cap:'); toy(False)
print('(A) degree-5 variant (face v y0 y1 subdivided by w, c(w)=a):'); toy(True)

# ---------------- (B) the witnesses ----------------
def load(path):
    n = None; E = []; C = []
    for line in open(path):
        p = line.split()
        if not p or p[0].startswith('#'): continue
        if p[0] == 'V': n = int(p[1])
        elif p[0] == 'E': E.append((int(p[1]), int(p[2])))
        elif p[0] == 'C': C.append(p[-1])
    if n is None: n = 1 + max(max(e) for e in E)
    adj = {i: set() for i in range(n)}
    for a, b in E: adj[a].add(b); adj[b].add(a)
    return n, adj, C

anc = sys.argv[1]
for name in ('witness67.txt', 'witness81.txt', 'witness87.txt'):
    n, adj, C = load(anc + '/' + name)
    ring = adj[0]; V = list(range(1, n))
    start = tuple('abcd'.index(ch) for ch in C[0])
    def chains(c):
        for a, b in itertools.combinations(range(4), 2):
            vis = set()
            for s in V:
                if c[s-1] in (a, b) and s not in vis:
                    comp = [s]; vis.add(s); i = 0
                    while i < len(comp):
                        z = comp[i]; i += 1
                        for w in adj[z]:
                            if w != 0 and w not in vis and c[w-1] in (a, b): vis.add(w); comp.append(w)
                    yield (a, b), comp
    seen = {start}; dq = deque([start])
    while dq:
        c = dq.popleft()
        for (a, b), comp in chains(c):
            d = list(c)
            for z in comp: d[z-1] = a + b - d[z-1]
            d = tuple(d)
            if d not in seen: seen.add(d); dq.append(d)
    allbad = all(len({c[r-1] for r in ring}) == 4 for c in seen)
    stats = {}; problems = 0; nmiss = 0
    for c in seen:
        for P, comp in chains(c):
            S = set(comp)
            if S & ring: continue
            nmiss += 1
            ne = sum(1 for a in S for b in adj[a] if b in S) // 2
            tree = ne == len(S) - 1
            kc = comps_without(adj, S, {0})
            nd, two = dual_components(adj, S)
            cut = sum(1 for a in S for b in adj[a] if b not in S)
            key = (tuple(sorted(S)), cut, tree, kc, nd, two)
            stats[key] = stats.get(key, 0) + 1
            if not (tree and kc == 1 and nd == 1 and two): problems += 1
    print('(B) %s: labelled class %d (= %d up to names), all bad %s; ring-missing chain occurrences %d; failures %d'
          % (name, len(seen), len(seen)//24, allbad, nmiss, problems))
    for (S, cut, tree, kc, nd, two), m in sorted(stats.items()):
        print('    chain %s: cut length %d, induced tree %s, components of K-S %d, dual-cut components %d, 2-regular %s  (x%d)'
              % (list(S), cut, tree, kc, nd, two, m))
