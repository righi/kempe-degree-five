"""Referee P3 R4: recompute Proposition 3.1 ("the steps") and the plain-language claims of
section 3 of paper3_counterexample.tex (pass 8) from the ancillary witness files, independently.
Usage: python -I steps.py ANC_DIR FIG_DATA
Standard library only. Written from scratch by the round-4 referee."""
import sys, itertools
from collections import defaultdict, deque

anc, figdata = sys.argv[1], sys.argv[2]
LET = "abcd"

def load(path):
    n = None; E = []; C = []
    for ln in open(path):
        p = ln.split()
        if not p or p[0].startswith('#'):
            continue
        if p[0] == 'V': n = int(p[1])
        elif p[0] == 'E': E.append((int(p[1]), int(p[2])))
        elif p[0] == 'C': C.append((p[2], p[3]))
    adj = defaultdict(set)
    for x, y in E:
        adj[x].add(y); adj[y].add(x)
    return n, E, adj, C

def canon(col):  # col: tuple over vertices 1..n-1 ; normalise by first occurrence
    m = {}; out = []
    for c in col:
        if c not in m: m[c] = LET[len(m)]
        out.append(m[c])
    return ''.join(out)

def chains(col, adj, n, pair):
    # col: string, index i-1 = vertex i ; K = G - 0
    vs = [v for v in range(1, n) if col[v-1] in pair]
    seen = set(); out = []
    for s in vs:
        if s in seen: continue
        comp = []; dq = [s]; seen.add(s)
        while dq:
            x = dq.pop(); comp.append(x)
            for y in adj[x]:
                if y != 0 and y not in seen and col[y-1] in pair:
                    seen.add(y); dq.append(y)
        out.append(frozenset(comp))
    return out

def switch(col, comp, pair):
    a, b = pair; l = list(col)
    for v in comp:
        l[v-1] = b if l[v-1] == a else a
    return ''.join(l)

PAIRS = [p for p in itertools.combinations(LET, 2)]

def proper(col, adj, n):
    return all(col[x-1] != col[y-1] for x in range(1, n) for y in adj[x] if y > x and y != 0)

def closure(seed, adj, n):
    s0 = canon(seed); seen = {s0}; dq = deque([s0]); edges = set(); nsw = 0; ntriv = 0
    while dq:
        c = dq.popleft()
        for pr in PAIRS:
            for ch in chains(c, adj, n, pr):
                d = canon(switch(c, ch, pr)); nsw += 1
                if d == c: ntriv += 1; continue
                edges.add(frozenset((c, d)))
                if d not in seen:
                    seen.add(d); dq.append(d)
    return seen, edges, nsw, ntriv

def run(name, path, ref81=None):
    n, E, adj, C = load(path)
    print(f"===== {name}: V={n} E={len(E)}")
    seed = C[0][1]
    S, edges, nsw, ntriv = closure(seed, adj, n)
    ring = [1, 2, 3, 4, 5]
    print(f"class size {len(S)}; all proper {all(proper(c, adj, n) for c in S)}; all bad {all(len(set(c[:5]))==4 for c in S)}")
    print(f"single-chain switches {nsw}: changing {nsw-ntriv}, renaming {ntriv}; edges {len(edges)}")
    nb = defaultdict(set)
    for e in edges:
        a, b = tuple(e); nb[a].add(b); nb[b].add(a)
    deg = {c: len(nb[c]) for c in S}
    t0 = canon(seed)
    # chords: edges between two degree-3 members
    chords = {e for e in edges if all(deg[x] == 3 for x in e)}
    cyc = edges - chords
    # orient: t1 = the cycle neighbour of t0 whose ring word is abcad (as the paper says)
    cands = [y for y in nb[t0] if frozenset((t0, y)) in cyc]
    t1 = [y for y in cands if y[:5] == 'abcad']
    assert len(t1) == 1, cands
    order = [t0, t1[0]]
    while len(order) < 20:
        nxt = [y for y in nb[order[-1]] if frozenset((order[-1], y)) in cyc and y != order[-2]]
        assert len(nxt) == 1; order.append(nxt[0])
    assert frozenset((order[-1], order[0])) in cyc
    idx = {c: k for k, c in enumerate(order)}
    print("chords:", sorted(tuple(sorted(idx[x] for x in e)) for e in chords))
    print("degrees even/odd:", sorted({deg[order[k]] for k in range(0, 20, 2)}), sorted({deg[order[k]] for k in range(1, 20, 2)}))
    # compare with figure data
    if figdata_rows and name == 'G87':
        same = all(figdata_rows[k] == order[k] for k in range(20))
        print("order/strings identical to fig_p3_cycle_data.txt:", same)
    if name == 'G81':
        listed = [canon(s) for _, s in C]
        pos = [idx.get(s) for s in listed]
        print("listed X0,Y0,...,X4,Y4 at positions:", pos)
    print("ring words t0..t19:", ' '.join(order[k][:5] for k in range(20)))
    # Prop 3.1 checks
    ok = defaultdict(bool); fails = []
    tchains = 0
    for k, t in enumerate(order):
        w = t[:5]
        x = [c for c in set(w) if w.count(c) == 2][0]
        pos = [j for j in range(5) if w[j] == x]
        # repeated on r_i, r_{i+2}
        i = [j for j in range(5) if w[j] == x and w[(j+2) % 5] == x][0]
        apex = (i+1) % 5
        r = lambda j: ring[j % 5]
        c = lambda j: t[r(j)-1]
        info = {}
        for pr in PAIRS:
            chs = chains(t, adj, n, pr)
            tchains += len(chs)
            res = []
            for ch in chs:
                d = canon(switch(t, ch, pr))
                res.append((len(ch), sorted(v for v in ch if v in ring), d))
            info[frozenset(pr)] = (chs, res)
        # (1)
        for pr in PAIRS:
            if x not in pr and len(info[frozenset(pr)][0]) != 1:
                fails.append((k, '1', pr))
        # (2)
        P2 = frozenset((x, c(i+3))); chs, res = info[P2]
        if len(chs) != 2: fails.append((k, '2count'))
        else:
            A = [ch for ch in chs if r(i+2) in ch and r(i+3) in ch]; B = [ch for ch in chs if r(i) in ch]
            if not (len(A) == 1 and len(B) == 1 and A[0] != B[0]): fails.append((k, '2sets'))
            if any(idx.get(rr[2]) != (k+1) % 20 for rr in res): fails.append((k, '2target'))
            d = switch(t, A[0], tuple(P2)) if A else None
            if d and not (d[r(i+2)-1] == t[r(i+3)-1] and d[r(i+3)-1] == t[r(i+2)-1] and all(d[r(j)-1] == t[r(j)-1] for j in (i, i+1, i+4))):
                fails.append((k, '2ring'))
        # (3)
        P3 = frozenset((x, c(i+4))); chs, res = info[P3]
        if len(chs) != 2: fails.append((k, '3count'))
        else:
            A = [ch for ch in chs if r(i) in ch and r(i+4) in ch]; B = [ch for ch in chs if r(i+2) in ch]
            if not (len(A) == 1 and len(B) == 1 and A[0] != B[0]): fails.append((k, '3sets'))
            if any(idx.get(rr[2]) != (k-1) % 20 for rr in res): fails.append((k, '3target'))
        # (4)
        P4 = frozenset((x, c(i+1))); chs, res = info[P4]
        if k % 2 == 1:
            if len(chs) != 1: fails.append((k, '4odd'))
        else:
            if len(chs) != 2: fails.append((k, '4even'))
            else:
                miss = [ch for ch in chs if not (ch & set(ring))]
                if len(miss) != 1: fails.append((k, '4miss'))
                if any(idx.get(rr[2]) != (k+10) % 20 for rr in res): fails.append((k, '4target'))
                j = (k//2) % 5
                exp = {16, 11+j} | ({84} if (name == 'G87' and j == 4) else set())
                if miss and set(miss[0]) != exp: fails.append((k, '4set', sorted(miss[0]), sorted(exp)))
        # all chains missing ring
        allmiss = [sorted(ch) for pr in PAIRS for ch in info[frozenset(pr)][0] if not (ch & set(ring))]
        if (k % 2 == 0 and len(allmiss) != 1) or (k % 2 == 1 and allmiss): fails.append((k, 'missing', allmiss))
        # next step: apex moves r_{i+1} -> r_{i+4}
        nw = order[(k+1) % 20][:5]
        i2 = [j for j in range(5) if nw[j] == nw[(j+2) % 5]][0]
        if (i2+1) % 5 != (i+4) % 5: fails.append((k, 'apex'))
        if k == 0 or k == 1:
            print(f"t_{k} ring {w} x={x} i={i} apex=r_{apex}")
            for pr in PAIRS:
                chs, res = info[frozenset(pr)]
                print("   ", ''.join(pr), [(s, ['r%d' % (v-1) for v in rv], idx.get(d, 'ren' if d == t else d)) for s, rv, d in res])
    print("Prop 3.1 failures:", fails if fails else "none")
    print("total chains over 20 members:", tchains)
    # t_{k+10} vs t_k: minimal number of differing vertices over renamings
    for k in range(20):
        a, b = order[k], order[(k+10) % 20]
        best = min((sum(1 for p, q in zip(a, b) if p != dict(zip(LET, perm))[q]), perm) for perm in itertools.permutations(LET))
        diffs = [v for v in range(1, n) if a[v-1] != dict(zip(LET, best[1]))[b[v-1]]]
        if k < 2 or k in (8, 9):
            print(f"  t_{k} vs t_{(k+10)%20}: {best[0]} differing vertices {diffs}")
        diffsets.setdefault(name, []).append(len(diffs))
    print("  differing counts k=0..19:", diffsets[name])
    # smaller/larger chain sizes for cycle edges
    sizes = []
    for k in range(20):
        a, b = order[k], order[(k+1) % 20]
        for pr in PAIRS:
            for ch in chains(a, adj, n, pr):
                if canon(switch(a, ch, pr)) == b: sizes.append(len(ch))
    print("  sizes of chains switched along cycle steps: min", min(sizes), "max", max(sizes))
    # nesting: is a chain switched at step k contained in one switched at step k+1? (vertex sets, both chains per step)
    # graph facts
    dist = {0: 0}; dq = deque([0])
    while dq:
        x = dq.popleft()
        for y in adj[x]:
            if y not in dist: dist[y] = dist[x]+1; dq.append(y)
    print("  dist(v,z)=", dist[16], " deg z,u0..u4:", [len(adj[v]) for v in (16, 11, 12, 13, 14, 15)])
    pf = []
    for j in range(5):
        u, w = 11+j, 11+(j+1) % 5
        third = [p for p in adj[u] & adj[w] if p != 16]
        pf.append(third)
    print("  third vertices of faces on u_i u_{i+1} away from z:", pf, " p3p4 adjacent:", 10 in adj[9])
    # Kittell alpha (both conventions) as steps
    al = set()
    for k, t in enumerate(order):
        w = t[:5]
        i = [j for j in range(5) if w[j] == w[(j+2) % 5]][0]
        A = i+1; B = w[i]
        for sgn in (1, -1):
            BL = ring[(A+sgn) % 5]; D = ring[(A-2*sgn) % 5]
            pr = (B, t[D-1])
            ch = [c_ for c_ in chains(t, adj, n, pr) if BL in c_][0]
            al.add((sgn, (idx[canon(switch(t, ch, pr))]-k) % 20))
    print("  Kittell alpha: (convention, step) pairs:", sorted(al))
    return order

figdata_rows = {}
diffsets = {}
for ln in open(figdata):
    p = ln.split()
    if len(p) == 6 and p[0].isdigit() and len(p[5]) == 86:
        figdata_rows[int(p[0])] = p[5]
o81 = run('G81', anc + '/witness81.txt')
o87 = run('G87', anc + '/witness87.txt')
# ring words agree between the two classes
print("ring words of G81 and G87 classes agree position-wise:", all(o81[k][:5] == o87[k][:5] for k in range(20)))

# addendum: smaller chain switched per cycle step (for "5 to 19 vertices")
for name, path, order in (('G81', anc + '/witness81.txt', o81), ('G87', anc + '/witness87.txt', o87)):
    n, E, adj, C = load(path)
    sm = []
    for k in range(20):
        a, b = order[k], order[(k+1) % 20]
        s = [len(ch) for pr in PAIRS for ch in chains(a, adj, n, pr) if canon(switch(a, ch, pr)) == b]
        sm.append(min(s))
    print(name, "smaller chain per step t_k->t_k+1:", sm, "range", min(sm), max(sm))
