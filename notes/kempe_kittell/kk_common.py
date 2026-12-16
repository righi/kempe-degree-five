"""Shared helpers: load the 81-vertex witness, compute the Kempe class of G - v (v = 0)
up to colour names, and the first-fit / Kempe-chain primitives used by the search and replay."""
import itertools, os
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
WITNESS = os.path.join(HERE, '..', 'quick_dec15', 'r3_witness_m64.txt')


def load(path=WITNESS):
    E = set(); C = []; n = None
    for line in open(path):
        p = line.split()
        if not p or p[0].startswith('#'):
            continue
        if p[0] == 'V':
            n = int(p[1])
        elif p[0] == 'E':
            a, b = int(p[1]), int(p[2]); E.add((min(a, b), max(a, b)))
        elif p[0] == 'C':
            C.append(p[-1])
    adj = [set() for _ in range(n)]
    for a, b in E:
        adj[a].add(b); adj[b].add(a)
    cols = []
    for s in C:
        col = [None] * n
        for i, ch in enumerate(s):
            col[i + 1] = 'abcd'.index(ch)
        cols.append(col)
    return n, adj, cols


V0 = 0  # the degree-5 vertex v


def norm(col, n):
    """canonical form of a colouring of G - v up to colour names (first-occurrence relabelling)."""
    m = {}; out = []
    for x in range(1, n):
        c = col[x]
        if c not in m:
            m[c] = len(m)
        out.append(m[c])
    return tuple(out)


def chain(col, adj, start, a, b, skip=V0):
    """vertex set of the (a,b)-Kempe chain of G - v containing start (col[start] in {a,b})."""
    seen = {start}; st = [start]
    while st:
        x = st.pop()
        for y in adj[x]:
            if y != skip and y not in seen and col[y] in (a, b):
                seen.add(y); st.append(y)
    return seen


def switch(col, adj, start, a, b):
    col = list(col)
    for x in chain(col, adj, start, a, b):
        col[x] = a + b - col[x]
    return col


def kempe_class(n, adj, col0):
    """all colourings Kempe-equivalent to col0 in G - v, up to colour names."""
    def from_t(t):
        c = [None] * n
        for i, k in enumerate(t):
            c[i + 1] = k
        return c
    t0 = norm(col0, n); seen = {t0}; q = deque([t0])
    while q:
        t = q.popleft(); c = from_t(t)
        for a, b in itertools.combinations(range(4), 2):
            done = set()
            for x in range(1, n):
                if c[x] in (a, b) and x not in done:
                    ch = chain(c, adj, x, a, b); done |= ch
                    c2 = list(c)
                    for y in ch:
                        c2[y] = a + b - c2[y]
                    t2 = norm(c2, n)
                    if t2 not in seen:
                        seen.add(t2); q.append(t2)
    return seen


def extendable(col, adj):
    return len({col[u] for u in adj[V0]}) < 4
