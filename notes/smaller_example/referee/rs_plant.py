"""rs_plant.py WITNESS OUTDIR -- planted positives / lemma tests built from G_67 (vertex 0 = v).
 g67_oct.txt   : octahedron insertion (3 new vertices) into the face (1,2,w) (two link vertices; w the other common
                 neighbour of 1,2): creates separating triangle {1,2,w}; Lemma 2.1 predicts the union of bad-only classes
                 of G+ - v has exactly 20 * 4 = 80 colourings (4 extensions of each of the 20).
 g67_stack.txt : one vertex stacked in a face far from v (forced colour): prediction 20.
 g67_ascii.txt : G_67 in plantri ascii (rotation from walking each link), for the audited program's P mode.
"""
import sys, os
def read(f):
    E = set(); n = None
    for l in open(f):
        p = l.split()
        if p and p[0] == 'V': n = int(p[1])
        if p and p[0] == 'E': a, b = int(p[1]), int(p[2]); E.add((min(a, b), max(a, b)))
    adj = {i: set() for i in range(n)}
    for a, b in E: adj[a].add(b); adj[b].add(a)
    return adj
def write(adj, f):
    with open(f, 'w') as o:
        o.write("V %d\n" % len(adj))
        for a in sorted(adj):
            for b in sorted(adj[a]):
                if a < b: o.write("E %d %d\n" % (a, b))
def rotation(adj, u):
    L = adj[u]; s = min(L); cyc = [s]; prev = None
    while True:
        nxt = [x for x in adj[cyc[-1]] & L if x != prev and x not in cyc[1:]]
        if len(cyc) == len(L):
            assert s in adj[cyc[-1]]; return cyc
        nxt = [x for x in nxt if x != s]
        assert len(nxt) >= 1
        prev = cyc[-1]; cyc.append(nxt[0])
def faces(adj):
    F = set()
    for a in adj:
        for b in adj[a]:
            for c in adj[a] & adj[b]: F.add(frozenset((a, b, c)))
    return F
adj = read(sys.argv[1]); out = sys.argv[2]; n = len(adj)
assert sum(len(x) for x in adj.values()) // 2 == 3 * n - 6
# octahedron into face (1,2,w)
w = [x for x in adj[1] & adj[2] if x != 0]; assert len(w) == 1; w = w[0]
A = {u: set(s) for u, s in adj.items()}; a, b, c = 1, 2, w; x, y, z = n, n + 1, n + 2
for u in (x, y, z): A[u] = set()
def e(p, q): A[p].add(q); A[q].add(p)
for p, q in [(a, x), (b, x), (b, y), (c, y), (c, z), (a, z), (x, y), (y, z), (z, x)]: e(p, q)
assert sum(len(t) for t in A.values()) // 2 == 3 * len(A) - 6
write(A, os.path.join(out, "g67_oct.txt"))
# stacked vertex in a face at distance >= 2 from v
far = [f for f in faces(adj) if not (f & (adj[0] | {0}))]
f = sorted(sorted(t) for t in far)[0]; B = {u: set(s) for u, s in adj.items()}; B[n] = set()
for p in f: B[n].add(p); B[p].add(n)
write(B, os.path.join(out, "g67_stack.txt"))
# ascii (rotation per vertex; the audited program only needs the cyclic order at degree-5 vertices)
with open(os.path.join(out, "g67_ascii.txt"), "wb") as o:
    o.write(("%d " % n).encode() + b",".join(bytes(97 + t for t in rotation(adj, u)) for u in range(n)) + b"\n")
print("octahedron face", (a, b, c), "stack face", f)
