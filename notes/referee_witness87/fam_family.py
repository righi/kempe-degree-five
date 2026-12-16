# Referee rebuild of the lock87/FAMILY.md construction (own code; nothing from lock87 is executed).
# usage: python -I fam_family.py ../quick_dec15/r3_witness_m64.txt ../lock87/witness87.txt [k ...]
import sys, itertools
from collections import deque

def load(path):
    n = None; E = set(); C = []
    for line in open(path):
        p = line.split()
        if not p or p[0].startswith('#'): continue
        if p[0] == 'V': n = int(p[1])
        elif p[0] == 'E':
            a, b = int(p[1]), int(p[2]); assert a != b; E.add((min(a, b), max(a, b)))
        elif p[0] == 'C': C.append(p[-1])
    adj = {i: set() for i in range(n)}
    for a, b in E: adj[a].add(b); adj[b].add(a)
    col = {i + 1: 'abcd'.index(ch) for i, ch in enumerate(C[0])}
    return adj, col

def add(adj, a, b):
    assert a != b
    adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)

def build(base_adj, base_col, k):
    """returns adj (labels: base ints, new vertices as tuples), coloring of all but 0"""
    adj = {x: set(s) for x, s in base_adj.items()}
    col = dict(base_col)
    u, p, q, v, y = 15, 10, 9, 31, 17
    # verify initial data
    assert adj[y] == {p, 18, 20, 24, v, 35, 37, q}, adj[y]
    assert u in adj[p] and u in adj[q] and q in adj[p]
    arc = [p, 18, 20, 24, v]   # boundary arc from p to v (first step)
    for i in range(1, k + 1):
        A, B, C, D, T, R = [(n_, i) for n_ in 'ABCDTR']; L = ('L', i)
        P, Q, V, Y, U = col[p], col[q], col[v], col[y], col[u]
        # remove y and diagonal pq
        for x in adj.pop(y): adj[x].discard(y)
        adj[p].discard(q); adj[q].discard(p)
        del col[y]
        for a, b in [(q, A), (A, B), (B, C), (C, D), (D, p), (u, A), (u, D), (v, B), (v, C)]: add(adj, a, b)
        for x in (u, A, B, C, D): add(adj, T, x)
        for x in (q, A, B, v, 35, 37): add(adj, L, x)
        for x in arc + [C, D]: add(adj, R, x)
        col.update({A: P, B: Q, C: P, D: Q, L: Y, R: Y, T: ({V, Y} - {U}).pop()})
        p, y = A, L
        arc = [A, B, v]
    return adj, col

def triangulation_ok(adj):
    E = {(a, b) for a in adj for b in adj[a] if repr(a) < repr(b)}
    n = len(adj); ok = True; tri = 0
    for a, b in E:
        c = adj[a] & adj[b]
        tri += len(c)
        if len(c) != 2: ok = False   # also = test 1 of FAMILY (all triangles facial)
    for x in adj:
        L = adj[x]
        if any(len(adj[w] & L) != 2 for w in L): ok = False
        s = next(iter(L)); seen = {s}; st = [s]
        while st:
            z = st.pop()
            for w in adj[z] & L:
                if w not in seen: seen.add(w); st.append(w)
        if seen != L: ok = False
    return ok, n, len(E), tri // 3, n - len(E) + tri // 3, min(map(len, adj.values()))

def short_cycles(adj):
    idx = {x: i for i, x in enumerate(sorted(adj, key=repr))}
    cyc = {3: set(), 4: set(), 5: set()}
    def ext(path):
        if len(path) >= 3 and path[0] in adj[path[-1]]: cyc[len(path)].add(frozenset(path))
        if len(path) == 5: return
        for w in adj[path[-1]]:
            if idx[w] > idx[path[0]] and w not in path: ext(path + [w])
    for s in adj: ext([s])
    def comps(S):
        seen = set(S); out = []
        for s in adj:
            if s in seen: continue
            c = 1; seen.add(s); st = [s]
            while st:
                z = st.pop()
                for w in adj[z]:
                    if w not in seen: seen.add(w); st.append(w); c += 1
            out.append(c)
        return sorted(out)
    res = {}
    for L in (3, 4, 5):
        sep = [comps(c) for c in cyc[L]]
        sep = [c for c in sep if len(c) > 1]
        res[L] = (len(cyc[L]), len(sep), sum(1 for c in sep if c[0] == 1 and len(c) == 2))
    return res

def kempe_closure(adj, col, center=0):
    V = sorted((x for x in adj if x != center), key=repr)
    def norm(c):
        m = {}; return tuple(m.setdefault(c[x], len(m)) for x in V)
    def proper(c): return all(c[a] != c[b] for a in V for b in adj[a] if b != center)
    assert proper(col)
    start = norm(col); seen = {start}; dq = deque([start]); nsw = {}
    while dq:
        t = dq.popleft(); c0 = dict(zip(V, t)); cnt = 0
        for c1, c2 in itertools.combinations(range(4), 2):
            vis = set()
            for s in V:
                if c0[s] in (c1, c2) and s not in vis:
                    comp = [s]; vis.add(s); i = 0
                    while i < len(comp):
                        z = comp[i]; i += 1
                        for w in adj[z]:
                            if w != center and w not in vis and c0[w] in (c1, c2): vis.add(w); comp.append(w)
                    c = dict(c0)
                    for z in comp: c[z] = c1 + c2 - c0[z]
                    cnt += 1
                    r = norm(c)
                    if r not in seen: seen.add(r); dq.append(r)
        nsw[t] = cnt
    link = adj[center]
    bad = all(len({dict(zip(V, t))[w] for w in link}) == 4 for t in seen)
    allprop = all(proper(dict(zip(V, t))) for t in seen)
    return seen, V, bad, allprop, norm

if __name__ == '__main__':
    base_adj, base_col = load(sys.argv[1])
    w87_adj, w87_col = load(sys.argv[2])
    ks = [int(a) for a in sys.argv[3:]] or [1, 2, 3, 4, 5, 6, 10, 23]
    # base class, for the lift comparison
    bseen, bV, bbad, _, _ = kempe_closure(base_adj, base_col)
    print('base 81: class', len(bseen), 'all bad', bbad)
    # permanent equalities used by the proof
    pat = set()
    for t in bseen:
        c = dict(zip(bV, t))
        P, Q, V, Y, U = c[10], c[9], c[31], c[17], c[15]
        pat.add((len({P, Q, V, Y}) == 4, tuple(c[x] for x in (10, 18, 20, 24, 31, 35, 37, 9)) == (P, V, Q, P, V, P, V, Q), U in (V, Y)))
    print('base pattern (distinct PQVY, link pattern PVQPVPVQ, U in {V,Y}) over class:', pat)
    for k in ks:
        adj, col = build(base_adj, base_col, k)
        print('--- k =', k)
        if k == 1:
            # relabel: delete 17, old>17 -> old-1, A..L.. order A,B,C,D,T,L,R -> 80..86
            mp = {x: (x if x < 17 else x - 1) for x in adj if isinstance(x, int)}
            for j, nm in enumerate('ABCDTLR'): mp[(nm, 1)] = 80 + j
            E1 = {(min(mp[a], mp[b]), max(mp[a], mp[b])) for a in adj for b in adj[a]}
            E2 = {(a, b) for a in w87_adj for b in w87_adj[a] if a < b}
            print('identical to witness87 edge set:', E1 == E2, len(E1), len(E2))
            lifted = tuple(col[x] for x in sorted(mp, key=lambda z: mp[z]) if mp[x] != 0)
            seed87 = tuple(w87_col[i] for i in range(1, 87))
            print('lifted seed equals witness87 seed up to names:',
                  [dict() for _ in [0]] and (lambda a, b: len(set(zip(a, b))) == len(set(a)) == len(set(b)))(lifted, seed87))
        tri = triangulation_ok(adj)
        print('triangulation ok/n/E/F/Euler/mindeg:', tri, ' deg u=15:', len(adj[15]), '(claim 5+3k =', 5 + 3 * k, ')')
        sc = short_cycles(adj)
        print('cycles (count, separating, separating isolating 1 vertex):', sc)
        seen, V, bad, allprop, norm = kempe_closure(adj, col)
        # lift every base state, compare with closure
        lifts = set()
        for t in bseen:
            c = dict(zip(bV, t)); c = {x: c[x] for x in bV}
            _, lc = build(base_adj, c, k)
            lifts.add(norm(lc))
        print('class size', len(seen), 'all bad', bad, 'all proper', allprop, '| lifts of 20 base states == class:', lifts == seen)
        z = 16
        print('z=16 degree', len(adj[z]), 'neighbour degrees', sorted((repr(w), len(adj[w])) for w in adj[z]))
