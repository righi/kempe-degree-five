"""Shared helpers for the second ChatGPT-review referee checks (own code; standard library only).
Colourings: tuples indexed by vertex 0..n-1, entry at v=0 is -1 (G-v colourings) unless stated; colours 0..3."""
import itertools
from collections import deque


def load(path):
    n = None; E = set(); C = []
    for line in open(path):
        p = line.split()
        if not p or p[0].startswith('#'):
            continue
        if p[0] == 'V':
            n = int(p[1])
        elif p[0] == 'E':
            a, b = int(p[1]), int(p[2]); assert a != b
            E.add((min(a, b), max(a, b)))
        elif p[0] == 'C':
            C.append(p[-1])
    adj = {x: set() for x in range(n)}
    for a, b in E:
        adj[a].add(b); adj[b].add(a)
    return n, adj, C


def from_string(s, alphabet='abcd'):
    return tuple([-1] + [alphabet.index(ch) for ch in s])


def norm(c, verts):
    m = {}
    return tuple(m.setdefault(c[x], len(m)) for x in verts)


def pair_components(adj, c, x, y, verts):
    """components of the xy-subgraph of colouring c on vertex set verts (excluded vertices have c=-1)"""
    sub = {a for a in verts if c[a] in (x, y)}
    out = []; seen = set()
    for s in sub:
        if s in seen:
            continue
        comp = {s}; seen.add(s); st = [s]
        while st:
            a = st.pop()
            for b in adj[a]:
                if b in sub and b not in seen:
                    seen.add(b); comp.add(b); st.append(b)
        out.append(comp)
    return out


def switch(c, S, x, y):
    d = list(c)
    for a in S:
        d[a] = y if c[a] == x else x
    return tuple(d)


def all_switches(adj, c, verts):
    """list of (pair, component, result) for every single Kempe change"""
    out = []
    for x, y in itertools.combinations(range(4), 2):
        for S in pair_components(adj, c, x, y, verts):
            out.append(((x, y), S, switch(c, S, x, y)))
    return out


def closure_names(adj, c0, verts, limit=10**6):
    """Kempe class up to colour names (normal forms over verts)"""
    start = norm(c0, verts); seen = {start}; dq = deque([start])
    pos = {x: i for i, x in enumerate(verts)}
    nmax = max(adj) + 1
    while dq:
        t = dq.popleft()
        c = [-1] * nmax
        for x, i in pos.items():
            c[x] = t[i]
        for _, _, d in all_switches(adj, c, verts):
            r = norm(d, verts)
            if r not in seen:
                seen.add(r); dq.append(r)
                if len(seen) > limit:
                    raise RuntimeError('limit')
    return seen


def expand(t, verts, nmax):
    c = [-1] * nmax
    for x, col in zip(verts, t):
        c[x] = col
    return tuple(c)


def labelled_closure(adj, c0, verts):
    seen = {c0}; dq = deque([c0])
    while dq:
        c = dq.popleft()
        for _, _, d in all_switches(adj, c, verts):
            if d not in seen:
                seen.add(d); dq.append(d)
    return seen
