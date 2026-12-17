"""rm_core.py -- independent referee code (stdlib only) for Ueno's boundary covering H_B(C) -> Gamma.

Written from Ueno's definitions (Zenodo 10.5281/zenodo.25260635, Def 2.2 p.8, table (3.1) p.10, Thm 3.2-3.3 pp.11-13,
Thm 3.6 p.15, Cor 3.9 p.18).  Does not import or run any um_*.py / ueno_check.py code.

Input format (data only): lines "V n", "E x y", "C t name string" (string[i-1] = colour of vertex i, letters a..d).
Vertex 0 = cone vertex v of degree 5; the disk is G - v; B = N(v).  Colours 0..3 = letters a..d.
"""
import itertools
from collections import deque

PAIRS = list(itertools.combinations(range(4), 2))


def read_graph(path):
    n = None
    edges = []
    seed = None
    with open(path, encoding="ascii") as fh:
        for line in fh:
            p = line.split()
            if not p or p[0].startswith("#"):
                continue
            if p[0] == "V":
                n = int(p[1])
            elif p[0] == "E":
                edges.append((int(p[1]), int(p[2])))
            elif p[0] == "C" and seed is None:
                seed = p[-1]
    adj = [set() for _ in range(n)]
    for x, y in edges:
        assert x != y
        adj[x].add(y)
        adj[y].add(x)
    assert len(seed) == n - 1, (len(seed), n)
    col = tuple([-1] + ["abcd".index(ch) for ch in seed])
    return adj, len(edges), col


def sphere_check(adj, nedges):
    """Return (triangles, ok) where ok means: every edge in exactly 2 triangles, every vertex link one cycle,
    and V - E + T = 2, i.e. the triangles form a simplicial 2-sphere (hence G is a planar triangulation in which
    every 3-cycle is a face)."""
    n = len(adj)
    tris = set()
    for x in range(n):
        for y in adj[x]:
            if y > x:
                for z in adj[x] & adj[y]:
                    if z > y:
                        tris.add((x, y, z))
    ok = True
    cnt = {}
    for t in tris:
        for e in itertools.combinations(t, 2):
            cnt[e] = cnt.get(e, 0) + 1
    if len(cnt) != nedges or any(c != 2 for c in cnt.values()):
        ok = False
    for v in range(n):
        # link graph: neighbours u,w adjacent in link iff (v,u,w) triangle
        nb = adj[v]
        ladj = {u: [w for w in nb if w in adj[u]] for u in nb}
        if any(len(l) != 2 for l in ladj.values()):
            ok = False
            continue
        start = next(iter(nb))
        seen = {start}
        dq = [start]
        while dq:
            u = dq.pop()
            for w in ladj[u]:
                if w not in seen:
                    seen.add(w)
                    dq.append(w)
        if len(seen) != len(nb):
            ok = False
    if n - nedges + len(tris) != 2:
        ok = False
    seen = {0}
    st = [0]
    while st:
        u = st.pop()
        for w in adj[u]:
            if w not in seen:
                seen.add(w)
                st.append(w)
    if len(seen) != n:   # connected closed surface with chi = 2 is the sphere
        ok = False
    return tris, ok


def boundary_cycle(adj):
    """B = N(0) as a cycle starting at its smallest vertex; returns one orientation."""
    B = sorted(adj[0])
    assert len(B) == 5
    cyc = [B[0]]
    prev = None
    while len(cyc) < 5:
        cur = cyc[-1]
        nxt = sorted(u for u in adj[cur] if u in adj[0] and u != prev and u not in cyc)
        prev = cur
        cyc.append(nxt[0])
    assert cyc[0] in adj[cyc[-1]]
    return cyc


def induced_boundary(adj, cyc):
    """True iff the only edges among B are the 5 cycle edges."""
    es = {frozenset((x, y)) for x in cyc for y in cyc if x < y and y in adj[x]}
    return es == {frozenset((cyc[i], cyc[(i + 1) % 5])) for i in range(5)}


class Disk:
    """Colourings of the disk D = G - v, as tuples indexed by vertex of G (entry 0 unused = -1)."""

    def __init__(self, adj, bcyc):
        self.adj = adj
        self.n = len(adj)
        self.V = list(range(1, self.n))
        self.dadj = [set(a) - {0} for a in adj]
        self.B = list(bcyc)            # b_0..b_4
        self.Bset = set(bcyc)

    def word(self, c):
        return tuple(c[b] for b in self.B)

    def component(self, c, start, x, y):
        comp = {start}
        st = [start]
        while st:
            u = st.pop()
            for w in self.dadj[u]:
                if w not in comp and (c[w] == x or c[w] == y):
                    comp.add(w)
                    st.append(w)
        return comp

    def components(self, c, x, y):
        seen = set()
        out = []
        for u in self.V:
            if (c[u] == x or c[u] == y) and u not in seen:
                comp = self.component(c, u, x, y)
                seen |= comp
                out.append(comp)
        return out

    @staticmethod
    def swap(c, comp, x, y):
        l = list(c)
        for u in comp:
            l[u] = y if c[u] == x else x
        return tuple(l)

    def exchanges(self, c):
        """All Kempe exchanges: yields (pair, comp, newcolouring, meets_boundary)."""
        for x, y in PAIRS:
            for comp in self.components(c, x, y):
                yield (x, y), comp, self.swap(c, comp, x, y), bool(comp & self.Bset)

    def J(self, c):
        return sum(len(self.components(c, x, y)) for x, y in PAIRS)


def full(w):
    return len(set(w)) == 4


def wtype(w):
    """type i: unique i with w_i == w_{i+2}."""
    ts = [i for i in range(5) if w[i] == w[(i + 2) % 5]]
    assert len(ts) == 1, w
    return ts[0]


def letters(w):
    i = wtype(w)
    return i, w[i], w[(i + 1) % 5], w[(i + 3) % 5], w[(i + 4) % 5]   # i, r, a, b, d


# table (3.1): (label, colour-pair as letter names, offsets).  Labels: U={r,a}{0,1,2}; V={a,b}{1,3}; W={a,d}{1,4};
# Z={b,d}{3,4}; R={r,b}{0}; P={r,b}{2,3}; F={r,d}{2}; Q={r,d}{0,4}.
TABLE = [("U", "ra", (0, 1, 2)), ("V", "ab", (1, 3)), ("W", "ad", (1, 4)), ("Z", "bd", (3, 4)),
         ("R", "rb", (0,)), ("P", "rb", (2, 3)), ("F", "rd", (2,)), ("Q", "rd", (0, 4))]
INVERSE_LABEL = {"U": "U", "V": "V", "W": "W", "Z": "Z", "R": "F", "F": "R", "P": "Q", "Q": "P"}


def gamma_ops(w):
    """Ueno's eight operations (3.1) on a full word: list of (label, new word, pair, positions)."""
    i, r, a, b, d = letters(w)
    name = {"r": r, "a": a, "b": b, "d": d}
    out = []
    for lab, pr, offs in TABLE:
        x, y = name[pr[0]], name[pr[1]]
        pos = [(i + o) % 5 for o in offs]
        l = list(w)
        for p in pos:
            assert l[p] in (x, y)
            l[p] = y if l[p] == x else x
        out.append((lab, tuple(l), frozenset((x, y)), frozenset(pos)))
    return out


def build_gamma():
    X = [w for w in itertools.product(range(4), repeat=5)
         if all(w[k] != w[(k + 1) % 5] for k in range(5)) and full(w)]
    E = {w: {lab: w2 for lab, w2, _, _ in gamma_ops(w)} for w in X}
    return X, E


def kempe_class(disk, seed, cap=10 ** 6):
    """Labelled Kempe class of seed (all exchanges, interior ones included)."""
    seen = {seed}
    dq = deque([seed])
    while dq:
        c = dq.popleft()
        for _, _, c2, _ in disk.exchanges(c):
            if c2 not in seen:
                seen.add(c2)
                dq.append(c2)
                if len(seen) > cap:
                    raise RuntimeError("class too large")
    return seen


def canon(c):
    """Colouring up to colour names: relabel by first appearance over vertices 1..n-1."""
    m = {}
    out = [-1]
    for x in c[1:]:
        if x not in m:
            m[x] = len(m)
        out.append(m[x])
    return tuple(out)


def permute(c, g):
    """Global colour permutation g (tuple, colour x -> g[x])."""
    return tuple(-1 if x < 0 else g[x] for x in c)


class Cover:
    """H_B(C) with its map to Gamma; the lift of every labelled Gamma-edge at every member."""

    def __init__(self, disk, C):
        self.disk = disk
        self.C = C
        self.lift = {}      # (c, label) -> c'
        self.interior = 0
        self.bad = []
        for c in C:
            w = disk.word(c)
            ops = {(pr, pos): (lab, w2) for lab, w2, pr, pos in gamma_ops(w)}
            nb = 0
            for (x, y), comp, c2, meets in disk.exchanges(c):
                if not meets:
                    self.interior += 1
                    continue
                nb += 1
                key = (frozenset((x, y)), frozenset(disk.B.index(u) for u in comp & disk.Bset))
                if key not in ops or disk.word(c2) != ops[key][1] or c2 not in C:
                    self.bad.append((c, key))
                    continue
                self.lift[(c, ops[key][0])] = c2
            if nb != 8:
                self.bad.append((c, "deg", nb))

    def fibre(self, w):
        return sorted(c for c in self.C if self.disk.word(c) == w)

    def F(self, c):
        return self.lift[(c, "F")]

    def R(self, c):
        return self.lift[(c, "R")]


def spanning_loops(X, E, w0):
    """BFS tree in Gamma at w0; returns list of closed walks (label sequences) at w0, one per non-tree edge."""
    par = {w0: None}
    order = [w0]
    dq = deque([w0])
    while dq:
        u = dq.popleft()
        for lab in sorted(E[u]):
            v = E[u][lab]
            if v not in par:
                par[v] = (u, lab)
                dq.append(v)
                order.append(v)
    assert len(par) == len(X)

    def path_from_root(v):
        labs = []
        while par[v] is not None:
            u, lab = par[v]
            labs.append(lab)
            v = u
        return labs[::-1]

    loops = []
    done = set()
    for u in X:
        for lab, v in E[u].items():
            key = frozenset(((u, lab), (v, INVERSE_LABEL[lab])))
            if key in done:
                continue
            done.add(key)
            if par.get(v) == (u, lab) or par.get(u) == (v, INVERSE_LABEL[lab]):
                continue
            back = [INVERSE_LABEL[l] for l in path_from_root(v)[::-1]]
            loops.append(path_from_root(u) + [lab] + back)
    return loops


def walk_words(E, w0, labs):
    ws = [w0]
    for l in labs:
        ws.append(E[ws[-1]][l])
    return ws


def lift_walk(cover, c, labs):
    for l in labs:
        c = cover.lift[(c, l)]
    return c


# ---------------- permutation groups (points 0..k-1, perms as tuples) ----------------
def pmul(p, q):
    """p then q."""
    return tuple(q[p[i]] for i in range(len(p)))


def pinv(p):
    r = [0] * len(p)
    for i, x in enumerate(p):
        r[x] = i
    return tuple(r)


def closure(gens, k):
    e = tuple(range(k))
    gens = list({g for g in gens if g != e})
    G = {e}
    dq = deque([e])
    while dq:
        g = dq.popleft()
        for s in gens:
            h = pmul(g, s)
            if h not in G:
                G.add(h)
                dq.append(h)
    return G


def cycle_type(p):
    seen = set()
    ct = []
    for i in range(len(p)):
        if i not in seen:
            l = 0
            j = i
            while j not in seen:
                seen.add(j)
                j = p[j]
                l += 1
            ct.append(l)
    return tuple(sorted(ct, reverse=True))


def cycles(p):
    seen = set()
    out = []
    for i in range(len(p)):
        if i not in seen:
            cyc = []
            j = i
            while j not in seen:
                seen.add(j)
                cyc.append(j)
                j = p[j]
            out.append(tuple(cyc))
    return out


def orbit(gens, x):
    s = {x}
    st = [x]
    while st:
        y = st.pop()
        for g in gens:
            if g[y] not in s:
                s.add(g[y])
                st.append(g[y])
    return s


def centralizer_in_sym(G, k):
    """Centralizer of permutation group G in Sym(k), for G transitive: brute force over images of point 0."""
    gens = list(G)
    out = []
    # transversal: for each point j, some g with g[0]=j
    trans = {}
    for g in G:
        trans.setdefault(g[0], g)
    for t in range(k):
        # candidate c with c(0)=t, c(g(0)) = g(t)
        c = [None] * k
        ok = True
        for j, g in trans.items():
            c[j] = g[t]
        if None in c or len(set(c)) != k:
            continue
        c = tuple(c)
        if all(pmul(c, g) == pmul(g, c) for g in gens):
            out.append(c)
    return out


def block_of(gens, k, a, b):
    """Finest block system with a,b in one block (union-find closure)."""
    par = list(range(k))

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    def union(x, y):
        x, y = f(x), f(y)
        if x == y:
            return False
        par[x] = y
        return True

    union(a, b)
    changed = True
    while changed:
        changed = False
        for g in gens:
            for x in range(k):
                if union(g[x], g[f(x)]):
                    changed = True
    blocks = {}
    for x in range(k):
        blocks.setdefault(f(x), []).append(x)
    return frozenset(frozenset(v) for v in blocks.values())


def all_block_systems(gens, k):
    systems = set()
    for b in range(1, k):
        s = block_of(gens, k, 0, b)
        if len(s) > 1:
            systems.add(s)
    return systems


def minimal_block_systems(systems):
    """Systems not strictly coarser than another non-trivial system (= finest non-trivial)."""
    def refines(s, t):  # s finer than t
        return all(any(bl <= bt for bt in t) for bl in s)
    return [s for s in systems if not any(t != s and refines(t, s) for t in systems)]
