"""Negative/positive kernel controls for sphereOk / conn5Ok (see SPHERE_NOTES.md).
Usage: python sphere_controls.py OUTDIR   then   lean OUTDIR/C*.lean   (expected outcomes: SPHERE_NOTES.md table)."""
import os, sys, itertools
OUT = sys.argv[1]
TPL = os.path.dirname(os.path.abspath(__file__))
chk = open(TPL + '/checks.lean.in', encoding='utf-8').read()
helpers = chk[:chk.index('/-! ## Colourings')]
i = chk.index('def edgesSorted'); helpers += chk[i:chk.index('def triangOk')]
sph = open(TPL + '/sphere.lean.in', encoding='utf-8').read()

def lean(name, n, edges, extra=''):
    edges = sorted(set(tuple(sorted(e)) for e in edges))
    adj = {x: set() for x in range(n)}
    for x, y in edges: adj[x].add(y); adj[y].add(x)
    L = ['namespace C%s' % name, 'def n : Nat := %d' % n,
         'def edges : List (Nat × Nat) := [' + ', '.join('(%d,%d)' % e for e in edges) + ']',
         'def adjMasks : List Nat := [' + ', '.join(str(sum(1 << y for y in adj[x])) for x in range(n)) + ']',
         'def adjLists : List (List Nat) := [' + ', '.join('[' + ','.join(map(str, sorted(adj[x]))) + ']' for x in range(n)) + ']',
         helpers,
         sph.replace('@LOW@', 'ctl').replace('@NM1@', str(n - 1)).replace('@N@', str(n)).replace('@E@', str(len(edges))),
         '/-- old triangOk without the N(0) clause -/',
         'def oldTri : Bool := Nat.beq edges.length (3 * n - 6) && edgesSorted edges && edges.all (fun e => Nat.blt e.1 e.2 && Nat.blt e.2 n) && edges.all (fun e => Nat.beq (popcount (n+1) (adjMasks.getD e.1 0 &&& adjMasks.getD e.2 0)) 2)',
         'theorem ctl_oldTri : oldTri = true := by decide +kernel',
         '/-- sphereOk without the two counts -/',
         'def sphereNoCount : Bool := edgesSorted edges && edges.all (fun e => Nat.blt e.1 e.2 && Nat.blt e.2 n) && adjMasks == (List.range n).map adjOf && Nat.beq (grow allV n (bit 0)) allV && (List.range n).all linkCycle',
         'theorem ctl_sphereNoCount : sphereNoCount = true := by decide +kernel',
         'end C%s' % name, '']
    open(os.path.join(OUT, 'C%s.lean' % name), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    print(name, 'n=%d E=%d 3n-6=%d' % (n, len(edges), 3 * n - 6))

def octa(o=0):  # poles o, o+1; equator o+2..o+5
    eq = [o + 2, o + 3, o + 4, o + 5]
    E = [(eq[i], eq[(i + 1) % 4]) for i in range(4)] + [(p, q) for p in (o, o + 1) for q in eq]
    return E

ico = [(0,1),(0,2),(0,3),(0,4),(0,5),(1,2),(2,3),(3,4),(4,5),(5,1),(1,6),(2,6),(2,7),(3,7),(3,8),(4,8),(4,9),(5,9),(5,10),(1,10),
       (6,7),(7,8),(8,9),(9,10),(10,6),(6,11),(7,11),(8,11),(9,11),(10,11)]

def read(f):
    n = None; E = []
    for line in open(f):
        t = line.split()
        if t and t[0] == 'V': n = int(t[1])
        if t and t[0] == 'E': E.append((int(t[1]), int(t[2])))
    return n, E

def torus(a, b):
    idx = lambda i, j: (i % a) * b + (j % b)
    E = set()
    for i in range(a):
        for j in range(b):
            for di, dj in ((1, 0), (0, 1), (1, 1)): E.add(tuple(sorted((idx(i, j), idx(i + di, j + dj)))))
    return a * b, sorted(E)

lean('Octa', 6, octa())                       # sphere: pass; conn5: FAIL (equator 4-cycle)
lean('Ico', 12, ico)                          # sphere + conn5: pass
n, E = read(os.path.join(TPL, '..', 'lean_witness87', 'witness87.txt'))
adj = {x: set() for x in range(n)}
for x, y in E: adj[x].add(y); adj[y].add(x)
# (a) bad edge move: delete an edge, add a chord between two vertices at distance >= 3
x, y = E[100]
def dist(s):
    d = {s: 0}; q = [s]
    for u in q:
        for v in adj[u]:
            if v not in d: d[v] = d[u] + 1; q.append(v)
    return d
ds = dist(x); far = max(ds, key=ds.get)
assert ds[far] >= 3; lean('BadMove87', n, [e for e in E if e != (x, y)] + [(x, far)]); print('bad move', (x, y), '->', (x, far), 'dist', ds[far])
# legal flip: xy in triangles xyz, xyw; replace by zw if z, w nonadjacent and N(z) & N(w) == {x, y} afterwards
for (x, y) in E:
    z, w = sorted(adj[x] & adj[y])
    if w not in adj[z] and adj[z] & adj[w] == {x, y}:
        lean('Flip87', n, [e for e in E if e != (x, y)] + [(z, w)]); print('flip', (x, y), '->', (z, w)); break
# (b) two octahedra glued at two antipodal pairs: connected, 3n-6 edges, every edge in two triangles, links of the
# two glued vertices are two disjoint 4-cycles
B = {6: 0, 7: 1, 8: 6, 9: 7, 10: 8, 11: 9}
lean('Pinch', 10, octa() + [(B[p], B[q]) for p, q in octa(6)])
# (b') disjoint union of a sphere (octahedron) and the 7-vertex torus (K7): 13 vertices, 33 = 3*13-6 edges
lean('OctaPlusK7', 13, octa() + [(6 + i, 6 + j) for i, j in itertools.combinations(range(7), 2)])
# (c) tori: K7 (7-vertex torus) and the 4x4 grid torus (all links hexagons, all triangles faces)
lean('K7', 7, list(itertools.combinations(range(7), 2)))
tn, tE = torus(4, 4); lean('Torus16', tn, tE)
# (b'') disjoint union of the octahedron and the 4x4 torus: 22 vertices, 60 = 3*22-6 edges, all links cycles
lean('OctaPlusTorus16', 6 + tn, octa() + [(6 + a, 6 + b) for a, b in tE])
