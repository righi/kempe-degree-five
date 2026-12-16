# Round 3: a check of a witness JSON that shares NO code with r3_ws.py / r2_k.py / chk.py.  Reads only the rotation system 'rot' and the
# strings 'w'.  (a) the graph is simple, every vertex's rotation is a cycle of its neighbours, face tracing gives only triangles and
# V - E + F = 2 (so: a triangulation of the sphere); networkx.check_planarity if available; (b) vertex 0 (= v) has degree 5;
# (c) each of the ten stored colourings of G - v is proper and uses all four colours on the five neighbours of v (so none extends to v);
# (d) the closure of stored colouring 0 under single Kempe-chain switches in G - v (colourings up to renaming of colours) is computed
# from scratch: its size, whether every member has four colours around v, and whether it contains the other nine stored colourings.
# usage: python -I r3_indep.py witness.json
import sys, json
from itertools import combinations
d = json.loads(open(sys.argv[1]).readline()); rot = {int(x): list(r) for x, r in d['rot'].items()}; w = {int(x): s for x, s in d['w'].items()}
V = sorted(rot); E = set()
for x in V:
    assert len(set(rot[x])) == len(rot[x]) and x not in rot[x]
    for y in rot[x]: assert x in rot[y]; E.add((min(x, y), max(x, y)))
# orientation-free (the stored cyclic orders are correct up to reversal at each vertex): the faces are the triangles {x, r[i], r[i+1]};
# every edge must lie in exactly two of them, every vertex link is the single cycle rot[x], the graph is connected, and V - E + F = 2.
faces = set(); inc = {e: 0 for e in E}
for x in V:
    r = rot[x]
    for i in range(len(r)):
        y, z = r[i], r[(i + 1) % len(r)]; assert (min(y, z), max(y, z)) in E, (x, y, z)
        faces.add(frozenset((x, y, z)))
for f in faces:
    a, b, c = sorted(f); inc[(a, b)] += 1; inc[(a, c)] += 1; inc[(b, c)] += 1
assert all(k == 2 for k in inc.values()) and all(sum(1 for f in () ) == 0 for _ in ())
cnt = {x: 0 for x in V}
for f in faces:
    for x in f: cnt[x] += 1
assert all(cnt[x] == len(rot[x]) for x in V)
seen = {V[0]}; st = [V[0]]
while st:
    x = st.pop()
    for y in rot[x]:
        if y not in seen: seen.add(y); st.append(y)
assert len(seen) == len(V)
F = len(faces)
print('(a) V = %d, E = %d, F = %d, V - E + F = %d; simple, connected, every edge in exactly two triangular faces, every link one cycle: True' % (len(V), len(E), F, len(V) - len(E) + F))
try:
    import networkx as nx
    G = nx.Graph(); G.add_edges_from(E); print('    networkx.check_planarity:', nx.check_planarity(G)[0], '; edges = 3V - 6:', len(E) == 3 * len(V) - 6)
except Exception as ex: print('    networkx not available (%s)' % type(ex).__name__)
v = 0; rim = rot[v]; print('(b) degree of v:', len(rim))
K = [x for x in V if x != v]; idx = {x: i for i, x in enumerate(K)}; nbr = [[idx[y] for y in rot[x] if y != v] for x in K]; rimi = [idx[x] for x in rim]
def proper(c): return all(c[i] != c[j] for i in range(len(K)) for j in nbr[i])
def canon(c):
    m = {}; out = []
    for q in c:
        if q not in m: m[q] = len(m)
        out.append(m[q])
    return tuple(out)
stored = []
for t in range(10):
    c = tuple('abcd'.index(w[x][t]) if isinstance(w[x], str) else w[x][t] for x in K)
    assert proper(c), t; stored.append(canon(c))
print('(c) ten stored colourings proper: True; colours around v:', [len({c[i] for i in rimi}) for c in stored], '; distinct:', len(set(stored)))
def nbrs(c):
    for (p, q) in combinations(range(4), 2):
        done = [False] * len(K)
        for s in range(len(K)):
            if done[s] or c[s] not in (p, q): continue
            comp = [s]; done[s] = True; st = [s]
            while st:
                x = st.pop()
                for y in nbr[x]:
                    if not done[y] and c[y] in (p, q): done[y] = True; comp.append(y); st.append(y)
            e = list(c)
            for x in comp: e[x] = p + q - c[x]
            yield canon(e)
cls = {stored[0]}; todo = [stored[0]]; LIMIT = 5000
while todo and len(cls) <= LIMIT:
    c = todo.pop()
    for e in nbrs(c):
        if e not in cls: cls.add(e); todo.append(e)
print('(d) Kempe class of stored colouring 0 in G - v: %s%d colourings; every member has 4 colours around v: %s; contains all ten stored: %s'
      % ('MORE THAN ' if len(cls) > LIMIT else '', len(cls), all(len({c[i] for i in rimi}) == 4 for c in cls), all(s in cls for s in stored)))
