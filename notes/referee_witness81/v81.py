"""Independent referee check of the 81-vertex witness (written without reading the existing verifiers).
usage: python -I v81.py <witness.txt>
Vertex side: Kempe closure of 4-colourings of G - v, normalised up to colour names.
Dual side: Tait 3-edge-colourings of the cubic dual five-pole of G - v, Kempe = switch one
two-colour cycle or stub-to-stub path; states = partitions into 3 matchings; type A/D from stubs.
"""
import sys
from collections import deque
import networkx as nx

path = sys.argv[1]
n = None; E = []; C = []
for ln in open(path):
    t = ln.split()
    if not t or t[0].startswith('#'): continue
    if t[0] == 'V': n = int(t[1])
    elif t[0] == 'E': E.append((int(t[1]), int(t[2])))
    elif t[0] == 'C': C.append(t[3])
    else: raise SystemExit('bad line ' + ln)
print('n', n, 'edges listed', len(E), 'colourings', len(C))
es = set()
for a, b in E:
    assert a != b and 0 <= a < n and 0 <= b < n, 'loop/range'
    k = (min(a, b), max(a, b)); assert k not in es, 'multi-edge'; es.add(k)
G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(E)
print('simple: OK; 3n-6 =', 3*n-6, 'm =', G.number_of_edges())
ok, emb = nx.check_planarity(G)
print('planar (networkx LR test):', ok)
assert ok and G.number_of_edges() == 3*n-6 and nx.is_connected(G)
# faces from the embedding
faces = set(); seen = set()
for u, w in emb.edges():
    if (u, w) in seen: continue
    f = emb.traverse_face(u, w, mark_half_edges=seen)
    faces.add(tuple(f))
print('faces', len(faces), 'all triangles:', all(len(f) == 3 for f in faces), 'Euler V-E+F =', n - G.number_of_edges() + len(faces))
degs = [d for _, d in G.degree()]
print('min degree', min(degs), 'deg v=0:', G.degree(0), 'nbrs', sorted(G[0]))
print('vertex connectivity:', nx.node_connectivity(G))
# 4-cuts check directly: no separating set of size 4 (node_connectivity already exact)
v = 0
ring = [1, 2, 3, 4, 5]
for i in range(5):
    assert G.has_edge(ring[i], ring[(i+1) % 5]), 'ring order'
H = G.copy(); H.remove_node(v)
Hv = sorted(H.nodes())
adj = {x: list(H[x]) for x in Hv}

def canon(col):  # col: dict vertex->colour; relabel by first occurrence along Hv
    m = {}; out = []
    for x in Hv:
        c = col[x]
        if c not in m: m[c] = len(m)
        out.append(m[c])
    return tuple(out)

idx = {x: i for i, x in enumerate(Hv)}
start = {x: 'abcd'.index(C[0][x-1]) for x in Hv}
for x in Hv:
    for y in adj[x]: assert start[x] != start[y], 'improper'
s0 = canon(start)

def kempe_nbrs(s):
    col = {x: s[idx[x]] for x in Hv}
    res = set()
    for a in range(4):
        for b in range(a+1, 4):
            done = set()
            for x in Hv:
                if col[x] not in (a, b) or x in done: continue
                comp = [x]; done.add(x); q = [x]
                while q:
                    y = q.pop()
                    for z in adj[y]:
                        if z not in done and col[z] in (a, b):
                            done.add(z); comp.append(z); q.append(z)
                c2 = dict(col)
                for y in comp: c2[y] = a + b - col[y]
                res.add(canon(c2))
    return res

cls = {s0}; q = deque([s0]); nedges = 0
while q:
    s = q.popleft()
    for t in kempe_nbrs(s):
        if t != s: nedges += 1
        if t not in cls:
            cls.add(t); q.append(t)
        assert len(cls) < 100000
print('VERTEX Kempe class size:', len(cls), 'directed nontrivial switch-edges', nedges)
bad = [len({s[idx[r]] for r in ring}) == 4 for s in cls]
print('members with 4 colours on N(v):', sum(bad), 'of', len(cls))
given = {canon({x: 'abcd'.index(c[x-1]) for x in Hv}) for c in C}
print('all listed colourings in class:', given <= cls, len(given))

# ---------------- dual five-pole ----------------
tri = [f for f in faces if v not in f]
print('inner triangles (internal dual vertices):', len(tri))
ekey = lambda a, b: (min(a, b), max(a, b))
Hedges = sorted(ekey(a, b) for a, b in H.edges())
eid = {e: i for i, e in enumerate(Hedges)}
inc = {e: [] for e in Hedges}  # dual endpoints
for k, f in enumerate(tri):
    for i in range(3):
        inc[ekey(f[i], f[(i+1) % 3])].append(('T', k))
stubs = []
for i in range(5):
    e = ekey(ring[i], ring[(i+1) % 5]); inc[e].append(('S', i)); stubs.append(eid[e])
assert all(len(inc[e]) == 2 for e in Hedges)
dadj = {}
for e in Hedges:
    p, r = inc[e]
    dadj.setdefault(p, []).append((r, eid[e])); dadj.setdefault(r, []).append((p, eid[e]))
assert all(len(dadj[('T', k)]) == 3 for k in range(len(tri)))
NE = len(Hedges)

def ecanon(ec):
    m = {}; return tuple(m.setdefault(c, len(m)) for c in ec)

def tait(col):  # colours 0..3 as Z2^2, edge colour = xor in 1..3
    return ecanon([col[a] ^ col[b] for a, b in Hedges])

def valid_edge(ec):
    for k in range(len(tri)):
        if len({ec[i] for _, i in dadj[('T', k)]}) != 3: return False
    return True

e0 = tait(start); assert valid_edge(e0)

def e_nbrs(ec):
    res = set()
    for a in range(3):
        for b in range(a+1, 3):
            done = set()
            for i in range(NE):
                if ec[i] not in (a, b) or i in done: continue
                comp = {i}; q = [i]
                while q:
                    j = q.pop()
                    for end in inc[Hedges[j]]:
                        for _, k in dadj[end]:
                            if k not in comp and ec[k] in (a, b):
                                comp.add(k); q.append(k)
                done |= comp
                e2 = list(ec)
                for j in comp: e2[j] = a + b - ec[j]
                t = ecanon(e2); assert valid_edge(t); res.add(t)
    return res

ecls = {e0}; q = deque([e0])
while q:
    s = q.popleft()
    for t in e_nbrs(s):
        if t not in ecls: ecls.add(t); q.append(t)
print('DUAL edge-Kempe (=Share) component size:', len(ecls))
img = set()
for s in cls:
    img.add(tait({x: s[idx[x]] for x in Hv}))
print('Tait image of vertex class == dual class:', img == ecls)

def typ(ec):
    sc = [ec[j] for j in stubs]
    cnt = {c: sc.count(c) for c in set(sc)}
    assert sorted(cnt.values()) == [1, 1, 3], sc
    single = [i for i in range(5) if cnt[sc[i]] == 1]
    d = (single[1] - single[0]) % 5
    return 'A' if d in (1, 4) else 'D'
types = [typ(s) for s in ecls]
print('types in dual class:', {t: types.count(t) for t in set(types)})
# Share relation check: states sharing a colour class (same edge set)
def classes(ec):
    return [frozenset(i for i in range(NE) if ec[i] == c) for c in range(3)]
L = list(ecls); cl = [classes(s) for s in L]
share = sum(1 for i in range(len(L)) for j in range(i+1, len(L)) if set(cl[i]) & set(cl[j]))
print('Share-adjacent pairs inside class:', share)
# closure under Share (any state sharing a class with a member): equals Kempe closure since
# sharing class M means the states differ on a union of {N,P} components.
# R-map cycle (canonical forward map): switch {M,P} path from tail stub
def Rmove(ec):
    sc = [ec[j] for j in stubs]
    single = [i for i in range(5) if sc.count(sc[i]) == 1]
    i, j = single
    if (j - i) % 5 != 3: i, j = j, i
    M, N = sc[i], sc[j]; P = 3 - M - N
    comp = {stubs[i]}; qq = [stubs[i]]
    while qq:
        a = qq.pop()
        for end in inc[Hedges[a]]:
            for _, k in dadj[end]:
                if k not in comp and ec[k] in (M, P): comp.add(k); qq.append(k)
    e2 = list(ec)
    for a in comp: e2[a] = M + P - ec[a]
    return ecanon(e2)
s = e0; orbit = [s]
while True:
    s = Rmove(s)
    if s == e0: break
    orbit.append(s); assert len(orbit) < 1000
print('R-orbit of colouring 0: length', len(orbit), 'inside class:', set(orbit) <= ecls)

# ---------------- consistency with proved results ----------------
def stubinfo(ec):
    sc = [ec[j] for j in stubs]
    single = [i for i in range(5) if sc.count(sc[i]) == 1]
    i, j = single
    if (j - i) % 5 != 3: i, j = j, i
    return i, j, sc[i], sc[j]          # tail pos, head pos, tail colour M, head colour N

def comps(ec, a, b):
    """components of the {a,b} subgraph: list of (edge set, closed?)"""
    done = set(); out = []
    for i in range(NE):
        if ec[i] not in (a, b) or i in done: continue
        comp = {i}; q = [i]
        while q:
            j = q.pop()
            for end in inc[Hedges[j]]:
                for _, k in dadj[end]:
                    if k not in comp and ec[k] in (a, b): comp.add(k); q.append(k)
        done |= comp
        out.append((comp, not any(j in stubs for j in comp)))
    return out

def hpar(ec):
    return sum(len(comps(ec, a, b)) for a, b in ((0, 1), (0, 2), (1, 2))) % 2

# balance: role-change cocycle on Share graph (DEF-SHARE) must be a coboundary
L = sorted(ecls); pos = {s: k for k, s in enumerate(L)}
def rolechange(s, t):
    cs, ct = classes(s), classes(t)
    common = [c for c in cs if c in ct]; assert len(common) == 1
    cm = common[0]
    ts, hs, Ms, Ns = stubinfo(s); tt, ht, Mt, Nt = stubinfo(t)
    stub_s = [k for k in range(5) if stubs[k] in cm]
    if len(stub_s) != 1: return 0
    k = stub_s[0]
    return int((k == ts and k == ht) or (k == hs and k == tt))
pot = {L[0]: 0}; q = [L[0]]; consistent = True; nviol = 0; nsw = 0
while q:
    s = q.pop()
    for t in L:
        if t == s or not (set(classes(s)) & set(classes(t))): continue
        rc = rolechange(s, t)
        if t not in pot: pot[t] = pot[s] ^ rc; q.append(t)
        elif pot[t] != pot[s] ^ rc: consistent = False
print('Thm 4.1 / Cor Dwalk: role-change cocycle is a coboundary (balanced):', consistent)
# violation-free: every single switch inside the class has h(s)+h(t) = r, r = [tail position changes]
for s in L:
    for a, b in ((0, 1), (0, 2), (1, 2)):
        for comp, closed in comps(s, a, b):
            e2 = list(s)
            for j in comp: e2[j] = a + b - s[j]
            t = ecanon(e2)
            if t == s: continue
            nsw += 1
            r = int(stubinfo(s)[0] != stubinfo(t)[0])
            if (hpar(s) + hpar(t)) % 2 != r: nviol += 1
print('switches (directed, nontrivial):', nsw, 'violations (dh != r):', nviol)
# Lemma S20 shape II: R 20-cycle; odd positions rigid, even positions one closed cycle of {tail,head} type
def closed_cycles(ec):
    return [(a, b, comp) for a, b in ((0, 1), (0, 2), (1, 2)) for comp, cl in comps(ec, a, b) if cl]
shape = []
for k, s in enumerate(orbit):
    cc = closed_cycles(s); ti, hi, M, N = stubinfo(s)
    shape.append((len(cc), [({a, b} == {M, N}, len(comp)) for a, b, comp in cc]))
print('R-orbit closed-cycle profile (count, [(is {T,H} type, dual length)]):')
print('  ', shape)
rig = [k for k, x in enumerate(shape) if x[0] == 0]; one = [k for k, x in enumerate(shape) if x[0] == 1 and x[1][0][0]]
print('rigid positions', rig, ' one-{T,H}-cycle positions', one)
# kappa relation s_{k+10} = kappa_C(s_k) at the one-cycle positions
okk = True
for k in one:
    a, b, comp = closed_cycles(orbit[k])[0]
    e2 = list(orbit[k])
    for j in comp: e2[j] = a + b - e2[j]
    okk &= ecanon(e2) == orbit[(k + 10) % 20]
print('s_{k+10} = kappa_C(s_k) at those positions:', okk)
# oracle placement: enclosed vertex sets of the closed cycles, distance from v
dist = nx.single_source_shortest_path_length(G, v)
encl = set()
for k in one:
    a, b, comp = closed_cycles(orbit[k])[0]
    cut = {Hedges[j] for j in comp}
    Hc = H.copy(); Hc.remove_edges_from(cut)
    side = [c for c in nx.connected_components(Hc) if ring[0] not in c]
    X = frozenset().union(*side); encl.add(X)
print('enclosed vertex sets of the closed cycles:', sorted(sorted(X) for X in encl))
common = frozenset.intersection(*encl)
print('common vertices', sorted(common), 'degrees', [G.degree(z) for z in common], 'dist from v', [dist[z] for z in common])
