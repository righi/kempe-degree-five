"""Part 1: symmetry and anatomy of G.  python -I anatomy.py > anatomy.out"""
import itertools
from collections import Counter, deque
import networkx as nx
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from w81 import load, rotation, NAMES

G, C = load(); n = G.number_of_nodes()
rot, emb = rotation(G)
deg = dict(G.degree())
print('V', n, 'E', G.number_of_edges(), 'faces', 2 * n - 4)
print('degree histogram', dict(sorted(Counter(deg.values()).items())))
print('degrees of v, r0..r4, p0..p4, u0..u4, z:', [deg[i] for i in range(17)])
print('degree list 17..80:', [deg[i] for i in range(17, n)])

# ---- automorphisms: G is 3-connected planar, so every automorphism is a map automorphism (Whitney);
# enumerate by fixing the image of one dart and an orientation.
def extend(d0, e0, flip):
    m = {d0[0]: e0[0]}; q = deque([(d0, e0)]); done = set()
    while q:
        (x, y), (X, Y) = q.popleft()
        if (x, y) in done: continue
        done.add((x, y))
        rx, rX = rot[x], rot[X]
        if len(rx) != len(rX): return None
        i, I = rx.index(y), rX.index(Y)
        for k in range(len(rx)):
            w = rx[(i + k) % len(rx)]; W = rX[(I + (-k if flip else k)) % len(rX)]
            if m.get(w, W) != W: return None
            m[w] = W
            q.append(((w, x), (W, X)))
    if len(set(m.values())) != n: return None
    return m

x0 = 0; y0 = rot[0][0]
auts = []
for X in G:
    if deg[X] != deg[x0]: continue
    for Y in G[X]:
        for flip in (False, True):
            m = extend((x0, y0), (X, Y), flip)
            if m and all(G.has_edge(m[a], m[b]) for a, b in G.edges()): auts.append((m, flip))
print('|Aut(G)| =', len(auts), '(orientation-preserving:', sum(1 for m, f in auts if not f), ')')
print('|Aut(G, v)| =', sum(1 for m, f in auts if m[0] == 0))
for m, f in auts:
    if any(m[i] != i for i in G): print('  nontrivial aut, reversing' if f else '  nontrivial aut', {i: m[i] for i in range(17)})

# ---- BFS layers
for src in (16, 0):
    L = nx.single_source_shortest_path_length(G, src)
    lay = {}
    for x, d in L.items(): lay.setdefault(d, []).append(x)
    print('BFS layers from', NAMES[src], {d: sorted(lay[d]) for d in sorted(lay)})
print('dist(v, z) =', nx.shortest_path_length(G, 0, 16))
R = [1, 2, 3, 4, 5]; P = [6, 7, 8, 9, 10]
print('rim-pentagon edges (primal adjacency r_i ~ p_j):', [(NAMES[a], NAMES[b]) for a in R for b in P if G.has_edge(a, b)])
print('for each annulus vertex the graph distance to rim R and to pentagon P:')
dR = nx.multi_source_dijkstra_path_length(G, set(R)); dP = nx.multi_source_dijkstra_path_length(G, set(P))
ann = list(range(17, n))
print('  (dR,dP) histogram over annulus 17..80:', dict(sorted(Counter((dR[x], dP[x]) for x in ann).items())))

# ---- faces, dual distance between R and P inside the annulus
faces = set()
for x in G:
    for y in G[x]:
        f = emb.traverse_face(x, y); faces.add(tuple(sorted(f)))
faces = sorted(faces)
print('number of faces', len(faces))
inner = {16, 11, 12, 13, 14, 15}
def region(f):
    if 0 in f: return 'cap'
    if set(f) & inner: return 'patch'
    return 'annulus'
ann_faces = [f for f in faces if region(f) == 'annulus']
print('faces: cap', sum(region(f) == 'cap' for f in faces), 'patch', sum(region(f) == 'patch' for f in faces), 'annulus', len(ann_faces))
# dual graph of annulus faces (adjacent across an edge not on R or P)
Rset, Pset = set(R), set(P)
edge_faces = {}
for f in ann_faces:
    for a, b in itertools.combinations(f, 2): edge_faces.setdefault(frozenset((a, b)), []).append(f)
D = nx.Graph(); D.add_nodes_from(ann_faces)
for e, fs in edge_faces.items():
    if len(fs) == 2: D.add_edge(*fs)
Rf = [f for f in ann_faces if any(frozenset(e) <= Rset and len(set(e)) == 2 for e in itertools.combinations(f, 2))]
Pf = [f for f in ann_faces if any(frozenset(e) <= Pset for e in itertools.combinations(f, 2))]
print('annulus faces on a rim edge:', len(Rf), 'on a pentagon edge:', len(Pf))
dd = nx.multi_source_dijkstra_path_length(D, set(Rf))
print('dual distance (number of dual edges) from a rim-edge face to a pentagon-edge face:', min(dd[f] for f in Pf))
print('   => a closed curve around the annulus... minimal dual cut between R and P: see sep cycles below')
# edge-crossing distance from rim (as a curve) to pentagon: number of annulus edges a curve from R to P must cross
# = min over dual paths starting at a face touching R (vertex or edge) ... report vertex version too
Rv = [f for f in ann_faces if set(f) & Rset]; Pv = [f for f in ann_faces if set(f) & Pset]
dd2 = nx.multi_source_dijkstra_path_length(D, set(Rv))
print('dual distance from a face touching R to a face touching P:', min(dd2[f] for f in Pv))
# faces touching both
print('annulus faces touching both R and P:', [tuple(NAMES.get(x, x) for x in f) for f in ann_faces if set(f) & Rset and set(f) & Pset])
# max-flow style: number of vertex-disjoint R-P paths in the annulus (Menger) and edge cuts
A = G.subgraph(set(range(1, n)) - inner).copy()
A.add_node('S'); A.add_node('T')
for r in R: A.add_edge('S', r)
for p in P: A.add_edge('T', p)
print('vertex-disjoint R-P paths in the annulus:', nx.node_connectivity(A, 'S', 'T'))

# ---- Birkhoff diamonds (as struct81.py)
dia = []
for x, y in G.edges():
    if deg[x] != 5 or deg[y] != 5: continue
    com = list(set(G[x]) & set(G[y]))
    for a, b in itertools.combinations(com, 2):
        if deg[a] == 5 and deg[b] == 5 and not G.has_edge(a, b):
            S = {x, y, a, b}; ring = set().union(*(set(G[s]) for s in S)) - S
            ok = len(ring) == 6 and all(sum(1 for r in G[w] if r in ring) == 2 for w in ring)
            if ok: dia.append(((x, y), (a, b), tuple(sorted(ring))))
print('Birkhoff diamonds (axis | tips | ring), distance of the diamond from v and from z:', len(dia))
for (x, y), (a, b), ring in dia:
    S = [x, y, a, b]
    print('   axis', x, y, 'tips', a, b, 'ring', ring, 'dist v', min(nx.shortest_path_length(G, 0, s) for s in S),
          'dist z', min(nx.shortest_path_length(G, 16, s) for s in S))

# ---- separating cycles of length 5 and 6 (induced cycles whose removal leaves >= 2 components)
def cycles_upto(L):
    out = set()
    for s in sorted(G):
        st = [(s, [s])]
        while st:
            u, p = st.pop()
            for w in G[u]:
                if w == s and len(p) >= 3: out.add(tuple(p))
                elif w > s and w not in p and len(p) < L: st.append((w, p + [w]))
    res = {}
    for c in out: res.setdefault(frozenset(c), c)
    return res
cyc = cycles_upto(6)
summary = Counter(); nontriv = []
for S, c in cyc.items():
    H = G.copy(); H.remove_nodes_from(S)
    comps = sorted((len(k) for k in nx.connected_components(H)))
    if len(comps) < 2: continue
    small = comps[0]
    summary[(len(S), small)] += 1
    if small >= 2: nontriv.append((len(S), small, c, sorted(min(nx.connected_components(H), key=len))))
print('separating cycles of length <=6: (length, size of smaller side) -> count', dict(sorted(summary.items())))
print('  explanation: (5,1) = links of degree-5 vertices; (6,1) = links of degree-6 vertices; (6,2) = rings of an edge of two degree-5 vertices')
for L, s, c, inside in sorted(nontriv):
    if s > 2: print('  separating', L, '-cycle', c, 'smaller side', s, inside)
two = [(c, inside) for L, s, c, inside in nontriv if s == 2]
print('  (6,2) cycles: inner edges', sorted(tuple(i) for c, i in two))
