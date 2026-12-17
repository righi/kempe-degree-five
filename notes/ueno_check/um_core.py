"""um_core.py: boundary covering H_B(C) -> Gamma of Ueno (Zenodo 10.5281/zenodo.25260635), own code, stdlib only.

Library used by um_monodromy.py.  Graph convention as in ueno_check.py: vertex 0 = v (degree 5), N(v) = {1..5};
Ueno's pentagonal disk = G - v, boundary B = N(v), oriented by the face orientation.  Colours 0..3.
"""
import itertools
from collections import deque

PAIRS = list(itertools.combinations(range(4), 2))


def load_witness(path):
    N = None; E = []; CS = []
    for line in open(path, encoding="ascii"):
        p = line.split()
        if not p or p[0].startswith("#"): continue
        if p[0] == "V": N = int(p[1])
        elif p[0] == "E": E.append((int(p[1]), int(p[2])))
        elif p[0] == "C": CS.append(p[-1])
    if N is None: N = 1 + max(max(e) for e in E)
    adj = [set() for _ in range(N)]
    for a, b in E: adj[a].add(b); adj[b].add(a)
    start = tuple([-1] + ["abcd".index(ch) for ch in CS[0]][:N - 1])
    return adj, start


def boundary_order(adj):
    """B = N(0) in the cyclic order induced by a consistent face orientation (as in ueno_check.py)."""
    N = len(adj)
    tris = set()
    for x in range(N):
        for y in adj[x]:
            if y > x:
                for z in adj[x] & adj[y]:
                    if z > y: tris.add((x, y, z))
    assert len(tris) == 2 * N - 4, "not a triangulation without separating triangles"
    ef = {}
    for t in tris:
        for e in itertools.combinations(t, 2): ef.setdefault(frozenset(e), []).append(t)
    t0 = min(tris); orient = {t0: t0}; dq = deque([t0])
    while dq:
        t = dq.popleft(); o = orient[t]
        for k in range(3):
            x, y = o[k], o[(k + 1) % 3]
            for t2 in ef[frozenset((x, y))]:
                if t2 != t and t2 not in orient:
                    z = [w for w in t2 if w not in (x, y)][0]; orient[t2] = (y, x, z); dq.append(t2)
    de = {(o[i], o[(i + 1) % 3]) for t, o in orient.items() if 0 not in t for i in range(3)}
    Bv = [1, 2, 3, 4, 5] if (1, 2) in de else [1, 5, 4, 3, 2]
    for j in range(5): assert (Bv[j], Bv[(j + 1) % 5]) in de
    return Bv


class Cover:
    def __init__(self, adj, start):
        self.adj = adj; N = len(adj); self.N = N
        assert adj[0] == {1, 2, 3, 4, 5}
        self.DV = list(range(1, N))
        self.Bv = boundary_order(adj); self.Bset = set(self.Bv)
        for u in self.DV:
            for w in adj[u]:
                if w: assert start[u] != start[w]
        # Kempe class (labelled) and the boundary-meeting exchange graph H_B(C)
        cls = {start}; dq = deque([start]); self.HB = {}; self.nint = 0
        while dq:
            c = dq.popleft(); nb = []
            for (x, y) in PAIRS:
                for S in self.comps(c, x, y):
                    c2 = self.swap(c, S, x, y)
                    if S & self.Bset: nb.append((c2, (x, y), S))
                    else: self.nint += 1
                    if c2 not in cls:
                        cls.add(c2); dq.append(c2)
                        if len(cls) > 200000: raise SystemExit("class too large")
            self.HB[c] = nb
        self.C = sorted(cls)
        self.full = all(len(set(self.word(c))) == 4 for c in self.C)

    def comps(self, c, x, y):
        seen = set(); res = []; adj = self.adj
        for s in self.DV:
            if c[s] in (x, y) and s not in seen:
                comp = {s}; st = [s]; seen.add(s)
                while st:
                    u = st.pop()
                    for w in adj[u]:
                        if w and w not in seen and c[w] in (x, y): seen.add(w); comp.add(w); st.append(w)
                res.append(frozenset(comp))
        return res

    @staticmethod
    def swap(c, S, x, y):
        l = list(c)
        for u in S: l[u] = x + y - c[u]
        return tuple(l)

    def word(self, c): return tuple(c[b] for b in self.Bv)


def wtype(w):
    for i in range(5):
        if w[i] == w[(i + 2) % 5]: return i


def letters(w):
    i = wtype(w); return i, w[i], w[(i + 1) % 5], w[(i + 3) % 5], w[(i + 4) % 5]


def relabel(c, g): return tuple([-1] + [g[x] for x in c[1:]])
