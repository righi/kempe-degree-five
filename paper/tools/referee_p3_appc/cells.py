# Referee checks of Lemmas C.5 (cells), C.6 (deleting a cell) and Theorem C.7 of
# paper3_counterexample.tex, Appendix C.
#  (1) build G_k from the edge list (E0)-(E4) ALONE (plus G_81) and compare with
#      referee_witness87/fam_family.py's build() for k=1..10, and with witness87.txt for k=1;
#  (2) check Lemma C.6 on all pairs for k=3..12 and all j in 2..k-1;
#  (3) run (T1)(T2)(T3) of Lemma C.4 directly on G_k for k=1..30.
# usage (from this directory):
#   python -I cells.py ../../../avenues/quick_dec15/r3_witness_m64.txt ../witness87.txt ../../../avenues/referee_witness87
import sys, itertools, time

g81, w87, famdir = sys.argv[1:4]

def load(path):
    E = set()
    for line in open(path):
        p = line.split()
        if p and p[0] == 'E':
            a, b = int(p[1]), int(p[2]); assert a != b; E.add(frozenset((a, b)))
    return E

E81 = load(g81)
u, w, q = 15, 31, 9

def paper_Gk(k):
    """edge set of G_k from (E0)-(E4); vertices: ints (Phi), 'L', (X, i)"""
    E = set()
    def e(a, b): assert a != b; E.add(frozenset((a, b)))
    # (E0)
    for f in E81:
        if 17 in f or f == frozenset((9, 10)): continue
        E.add(f)
    for x in (q, w, 35, 37): e('L', x)
    Z = lambda X, i: (X, i)
    for i in range(1, k + 1):  # (E1)
        A, B, C, D, T, R = [Z(X, i) for X in 'ABCDTR']
        for a, b in [(A, B), (B, C), (C, D), (T, A), (T, B), (T, C), (T, D), (R, C), (R, D),
                     (u, A), (u, D), (u, T), (w, B), (w, C), (w, R)]: e(a, b)
    for i in range(2, k + 1):  # (E2)
        e(Z('D', i), Z('A', i - 1)); e(Z('R', i), Z('A', i - 1)); e(Z('R', i), Z('B', i - 1))
    for x in (10,): e(Z('D', 1), x)  # (E3)
    for x in (10, 18, 20, 24): e(Z('R', 1), x)
    e(q, Z('A', k)); e('L', Z('A', k)); e('L', Z('B', k))  # (E4)
    return E

def adj_of(E):
    adj = {}
    for f in E:
        a, b = tuple(f); adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
    return adj

# ---------- (1) comparison with fam_family.py and witness87
sys.path.insert(0, famdir)
import fam_family as FF
base_adj, base_col = FF.load(g81)
ok1 = True
for k in range(1, 11):
    Ep = paper_Gk(k)
    fadj, _ = FF.build(base_adj, base_col, k)
    mp = lambda x: ('L', k) if x == 'L' else x
    Ef = {frozenset((a, b)) for a in fadj for b in fadj[a]}
    Epm = {frozenset(map(mp, f)) for f in Ep}
    nv = len(adj_of(Ep))
    same = Epm == Ef
    ok1 &= same and nv == 81 + 6 * k and len(Ep) == 3 * nv - 6
    print('k=%d paper list: n=%d E=%d (3n-6=%d); equal to fam_family build: %s' % (k, nv, len(Ep), 3 * nv - 6, same))
# k = 1 against witness87.txt (old labels >17 drop by one; A,B,C,D,T,L,R -> 80..86)
E87 = load(w87)
lab = {}
for X, n in zip('ABCDTLR', range(80, 87)): lab[(X, 1) if X != 'L' else 'L'] = n
mp87 = lambda x: lab[x] if not isinstance(x, int) else (x if x < 17 else x - 1)
same87 = {frozenset(map(mp87, f)) for f in paper_Gk(1)} == E87
ok1 &= same87
print('k=1 paper list equals printed witness87 edge set:', same87, len(E87))

# ---------- (2) Lemma C.6 on all pairs
def pi_map(k, j):
    def pi(x):
        if isinstance(x, tuple):
            X, i = x
            assert i != j
            return (X, i) if i < j else (X, i - 1)
        return x
    return pi

ok2 = True; nexcl_diff = 0
for k in range(3, 13):
    Ek = paper_Gk(k); Ek1 = paper_Gk(k - 1)
    Vk = sorted(adj_of(Ek), key=repr); Vk1 = set(adj_of(Ek1))
    for j in range(2, k):
        pi = pi_map(k, j)
        dom = [x for x in Vk if not (isinstance(x, tuple) and x[1] == j)]
        img = [pi(x) for x in dom]
        if len(set(img)) != len(dom) or set(img) != Vk1: ok2 = False
        cell = lambda x: x[1] if isinstance(x, tuple) else None
        for x, y in itertools.combinations(dom, 2):
            excl = {cell(x), cell(y)} == {j - 1, j + 1}
            a = frozenset((x, y)) in Ek; b = frozenset((pi(x), pi(y))) in Ek1
            if excl:
                if a != b: nexcl_diff += 1
            elif a != b:
                ok2 = False; print('C.6 FAIL', k, j, x, y, a, b)
print('Lemma C.6, k=3..12, all j, all pairs: ok =', ok2, '| excluded pairs where adjacency differs (expected, >0):', nexcl_diff)

# ---------- (3) local tests (T1)-(T3) directly
def local_tests(adj):
    V = sorted(adj, key=repr); idx = {x: i for i, x in enumerate(V)}
    A = [set(idx[y] for y in adj[x]) for x in V]; n = len(V)
    t1 = all(len(A[x] & A[y]) == 2 for x in range(n) for y in A[x])
    t2 = True
    for a in range(n):
        d2 = set()
        for b in A[a]: d2 |= A[b]
        for c in d2:
            if c <= a or c in A[a]: continue
            com = sorted(A[a] & A[c])
            if any(d not in A[b] for b, d in itertools.combinations(com, 2)): t2 = False
    bad5 = 0; n5 = 0
    for s in range(n):
        stack = [[s]]
        while stack:
            p = stack.pop()
            if len(p) == 5:
                if s in A[p[-1]] and p[1] < p[-1]:
                    if not (p[2] in A[p[0]] or p[3] in A[p[0]] or p[3] in A[p[1]] or p[4] in A[p[1]] or p[4] in A[p[2]]):
                        n5 += 1
                        dom = A[p[0]] & A[p[1]] & A[p[2]] & A[p[3]] & A[p[4]]
                        if not dom: bad5 += 1
                continue
            for x in A[p[-1]]:
                if x > s and x not in p:
                    # prune: keep the path induced except possibly the closing edge
                    if any(x in A[y] for y in p[:-1] if not (y == s and len(p) == 4)): continue
                    stack.append(p + [x])
    return t1, t2, bad5 == 0, n5

ok3 = True
for k in list(range(1, 31)):
    t0 = time.time()
    adj = adj_of(paper_Gk(k))
    t1, t2, t3, n5 = local_tests(adj)
    ok3 &= t1 and t2 and t3
    print('k=%2d n=%3d  T1 %s  T2 %s  T3 %s  induced 5-cycles %d  (%.1fs)' % (k, len(adj), t1, t2, t3, n5, time.time() - t0))
print('SUMMARY  C.5 list == fam_family (k<=10) and == witness87:', ok1, '| C.6:', ok2, '| T1-T3 hold for k=1..30:', ok3)

# negative control: G_81 has the separating pentagon p_0..p_4 (6..10), not a neighbourhood
t1, t2, t3, n5 = local_tests(adj_of(E81))
print('negative control G_81: T1 %s T2 %s T3 %s (expected T3 False)' % (t1, t2, t3))
