"""library functions copied from doubling.py"""
import itertools
from common import norm, all_switches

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


