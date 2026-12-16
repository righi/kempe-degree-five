"""Items M/N: the doubling lemma (a new vertex w whose neighbours in the deleted graph are two adjacent vertices x,y).
usage: python -I doubling.py ANC_DIR NRANDOM
(1) G87: facial insertions at v, d = 6..9, two insertion patterns; class size of the lifted colouring up to names.
(2) random small graphs (planar and non-planar): for EVERY Kempe class C of K (brute force over all colourings),
    test that the extensions of C to K + w form exactly one Kempe class of K + w, of size 2|C| - |C_2| up to names,
    where C_2 = members of C using exactly two colours."""
import sys, os, random, itertools
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, from_string, norm, closure_names, all_switches, expand

ANC = sys.argv[1]; NRANDOM = int(sys.argv[2])

# ---------------------------------------------------------------- (1) G87
n, adj, C = load(ANC + '/witness87.txt')
c0 = list(from_string(C[0]))
for pattern in ('chain', 'spread'):
    A = {x: set(s) for x, s in adj.items()}; col = list(c0); nn = n
    faces_used = []
    prev = None
    for step in range(4):
        if pattern == 'chain':
            x, y = (1, 2) if prev is None else (1, prev)   # face v,1,prev created by the previous insertion
        else:
            x, y = [(1, 2), (2, 3), (3, 4), (4, 5)][step]  # a different original face at v each time
        assert 0 in A[x] and 0 in A[y] and y in A[x] and len(A[0] & A[x] & A[y]) >= 0
        w = nn; nn += 1
        A[w] = {0, x, y}; A[0].add(w); A[x].add(w); A[y].add(w)
        col.append(min({0, 1, 2, 3} - {col[x], col[y]}))
        prev = w
        verts = list(range(1, nn))
        cls = closure_names(A, tuple(col), verts)
        ring = sorted(A[0])
        bad = all(len({t[verts.index(r)] for r in ring}) == 4 for t in cls)
        allfour = all(len(set(t)) == 4 for t in cls)
        print('G87 %s: d=%d |class| up to names = %d (20*2^(d-5) = %d) all bad %s, every member uses 4 colours %s'
              % (pattern, len(A[0]), len(cls), 20 * 2 ** (len(A[0]) - 5), bad, allfour))

# ---------------------------------------------------------------- (2) random small graphs


def all_colourings(nv, E):
    """all proper 4-colourings of vertices 0..nv-1 up to names (restricted growth strings)"""
    adj = {i: set() for i in range(nv)}
    for a, b in E: adj[a].add(b); adj[b].add(a)
    out = []; c = [-1] * nv
    def rec(i, m):
        if i == nv:
            out.append(tuple(c)); return
        for k in range(min(m + 1, 4)):
            if all(c[j] != k for j in adj[i] if j < i):
                c[i] = k; rec(i + 1, max(m, k + 1)); c[i] = -1
    rec(0, 0)
    return out, adj


def classes(nv, E):
    cols, adj = all_colourings(nv, E)
    verts = list(range(nv)); idx = {t: i for i, t in enumerate(cols)}
    parent = list(range(len(cols)))
    def find(a):
        while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for t in cols:
        for _, _, d in all_switches(adj, t, verts):
            parent[find(idx[t])] = find(idx[norm(d, verts)])
    cl = {}
    for t in cols: cl.setdefault(find(idx[t]), set()).add(t)
    return list(cl.values()), adj


def rand_graph(rnd, nv, p):
    return [(a, b) for a in range(nv) for b in range(a + 1, nv) if rnd.random() < p]


def rand_planar_tri(rnd, nv):
    F = [(0, 1, 2), (0, 2, 1)]; E = {(0, 1), (0, 2), (1, 2)}
    for x in range(3, nv):
        a, b, c = F.pop(rnd.randrange(len(F)))
        F += [(a, b, x), (b, c, x), (c, a, x)]
        E |= {(min(a, x), max(a, x)), (min(b, x), max(b, x)), (min(c, x), max(c, x))}
    return sorted(E)


rnd = random.Random(20261216)
stats = dict(graphs=0, classes=0, ok=0, doubled_exactly=0, with_2col_members=0, with_3col_member_no_2col=0, multi_class_graphs=0, fail=[])
for trial in range(NRANDOM):
    kind = trial % 3
    nv = rnd.randint(4, 8)
    if kind == 0: E = rand_graph(rnd, nv, 0.5)          # general (mostly non-planar for larger nv)
    elif kind == 1: E = rand_graph(rnd, nv, 0.75)       # dense, non-planar
    else: E = rand_planar_tri(rnd, nv)                  # planar (stacked) triangulation
    if not E: continue
    x, y = rnd.choice(E)
    E2 = E + [(x, nv), (y, nv)]
    cl, adj = classes(nv, E)
    cl2, adj2 = classes(nv + 1, E2)
    where = {}
    for i, S in enumerate(cl2):
        for t in S: where[t] = i
    stats['graphs'] += 1
    stats['multi_class_graphs'] += (len(cl) > 1)
    verts2 = list(range(nv + 1))
    for S in cl:
        stats['classes'] += 1
        ext = set()
        for t in S:
            for k in range(4):
                if k not in (t[x], t[y]):
                    ext.add(norm(list(t) + [k], verts2))
        ids = {where[e] for e in ext}
        n2 = sum(1 for t in S if len(set(t)) == 2)
        one = len(ids) == 1 and cl2[ids.pop()] == ext
        size_ok = len(ext) == 2 * len(S) - n2
        stats['ok'] += one and size_ok
        stats['doubled_exactly'] += (len(ext) == 2 * len(S))
        stats['with_2col_members'] += (n2 > 0)
        stats['with_3col_member_no_2col'] += (n2 == 0 and any(len(set(t)) == 3 for t in S))
        if not (one and size_ok):
            stats['fail'].append((nv, E, (x, y), len(S), len(ext), n2, one))
print('random graphs:', {k: (v if k != 'fail' else len(v)) for k, v in stats.items()})
if stats['fail']: print('first failures:', stats['fail'][:3])
print('classes with no 2-coloured member that doubled exactly:',
      stats['doubled_exactly'], 'of', stats['classes'] - stats['with_2col_members'] + 0, '(+ classes with 2-coloured members do not double)')
