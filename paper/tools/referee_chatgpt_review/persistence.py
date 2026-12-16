"""Referee check (tasks C, D): insert degree-3 vertices into faces at v and close the extended colouring
under all Kempe changes of G'-v.  usage: python -I persistence.py ANC_DIR
Also (task B, dual audit): number of pieces of the dual cut of every chain (meeting the ring or not)."""
import sys, itertools
from collections import deque

def load(path):
    n = None; E = []; C = []
    for line in open(path):
        p = line.split()
        if not p or p[0].startswith('#'): continue
        if p[0] == 'V': n = int(p[1])
        elif p[0] == 'E': E.append((int(p[1]), int(p[2])))
        elif p[0] == 'C': C.append(p[-1])
    if n is None: n = 1 + max(max(e) for e in E)
    adj = {i: set() for i in range(n)}
    for a, b in E: adj[a].add(b); adj[b].add(a)
    return n, adj, {i + 1: 'abcd'.index(ch) for i, ch in enumerate(C[0])}

def chains(adj, V, c):
    for a, b in itertools.combinations(range(4), 2):
        vis = set()
        for s in V:
            if c[s] in (a, b) and s not in vis:
                comp = [s]; vis.add(s); i = 0
                while i < len(comp):
                    z = comp[i]; i += 1
                    for w in adj[z]:
                        if w != 0 and w not in vis and c[w] in (a, b): vis.add(w); comp.append(w)
                yield (a, b), comp

def closure(adj, col):
    V = sorted(x for x in adj if x != 0)
    def norm(c):
        m = {}; return tuple(m.setdefault(c[x], len(m)) for x in V)
    start = norm(col); seen = {start}; dq = deque([start])
    while dq:
        c = dict(zip(V, dq.popleft()))
        for (a, b), comp in chains(adj, V, c):
            d = dict(c)
            for z in comp: d[z] = a + b - c[z]
            r = norm(d)
            if r not in seen: seen.add(r); dq.append(r)
    return V, seen, norm

anc = sys.argv[1]
for name in ('witness87.txt', 'witness67.txt'):
    n, adj, col = load(anc + '/' + name)
    V0, base, norm0 = closure(adj, col)
    print('%s: base class %d up to names, all bad %s' % (name, len(base),
          all(len({dict(zip(V0, t))[r] for r in adj[0]}) == 4 for t in base)))
    # check every edge face 0-1-2 exists (ring 1..5 cyclic)
    assert 2 in adj[1] and 1 in adj[0] and 2 in adj[0]
    adj2 = {x: set(s) for x, s in adj.items()}; col2 = dict(col)
    x, y = 1, 2
    for d in (6, 7):
        w = max(adj2) + 1
        for t in (0, x, y): adj2[t].add(w)
        adj2[w] = {0, x, y}
        col2[w] = min({0, 1, 2, 3} - {col2[x], col2[y]})
        # next insertion goes into the face 0, x, w
        y = w
        E = sum(len(s) for s in adj2.values()) // 2; N = len(adj2)
        V, seen, norm = closure(adj2, col2)
        bad = all(len({dict(zip(V, t))[r] for r in adj2[0]}) == 4 for t in seen)
        # every member restricts to a member of the base class (the proposition, checked directly)
        restr = all(norm0({z: dict(zip(V, t))[z] for z in V0}) in base for t in seen)
        rcover = {norm0({z: dict(zip(V, t))[z] for z in V0}) for t in seen} == base
        print('  d=%d: |V|=%d |E|=%d (3n-6=%d) deg v=%d; class of extended colouring: %d up to names; all bad %s;'
              ' every member restricts into the base class %s; restrictions cover the base class %s'
              % (d, N, E, 3*N-6, len(adj2[0]), len(seen), bad, restr, rcover))

# dual audit: pieces of the dual cut of every chain of every member of S_81 (= components of K - S)
n, adj, col = load(anc + '/witness81.txt')
V, base, _ = closure(adj, col)
hist = {}
for t in base:
    c = dict(zip(V, t))
    for P, comp in chains(adj, V, c):
        S = set(comp)
        rest = [x for x in V if x not in S]; seen = set(); k = 0
        for s in rest:
            if s in seen: continue
            k += 1; seen.add(s); st = [s]
            while st:
                z = st.pop()
                for w in adj[z]:
                    if w != 0 and w not in S and w not in seen: seen.add(w); st.append(w)
        key = ('meets ring' if S & adj[0] else 'misses ring', k)
        hist[key] = hist.get(key, 0) + 1
print('witness81, all chains of all 20 members: (type, #components of K-S) -> count:', sorted(hist.items()))
