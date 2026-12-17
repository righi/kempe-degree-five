"""um_epsilon.py: the two Z/2 characters of the monodromy G = D_4 of H_B(C) -> Gamma, and whether each is given by a
local edge-label formula (sum over the edges of a closed walk of a function of the edge's exchange label, mod 2).

Own code, stdlib only.  Usage: python -I um_epsilon.py WITNESS.txt
eta(g) = 1 iff g swaps the two parity blocks (Tutte parity, Thm 3.6: expected = number of type-changing edges mod 2)
eps(g) = 1 iff g is not in <M> (M = pi^-1 F^5, the 4-cycle): the "reflection" character that no D_l has.
"""
import sys, os, itertools
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from um_core import Cover, load_witness, wtype, letters, relabel, PAIRS

adj, start = load_witness(sys.argv[1]); cv = Cover(adj, start); C = cv.C; word = cv.word
assert cv.full
if len(C) != 480: sys.exit("um_epsilon.py is written for the degree-4 covers (|C| = 480)")
Gam = {}; fib = {}
for c in C:
    Gam[word(c)] = sorted({word(c2) for c2, _, _ in cv.HB[c]}); fib.setdefault(word(c), []).append(c)
X = sorted(Gam); LIFT = {(c, word(c2)): c2 for c in C for c2, _, _ in cv.HB[c]}
w0 = next(w for w in X if wtype(w) == 0); Q = fib[w0]; Qi = {q: k for k, q in enumerate(Q)}; deg = len(Q)

def Fmove(c):
    i, r, a, b, d = letters(word(c)); bv = cv.Bv[(i + 2) % 5]
    for S in cv.comps(c, r, d):
        if bv in S: return cv.swap(c, S, r, d)
_, r, a, b, d = letters(w0); pi = {r: d, d: a, a: b, b: r}; piinv = [0] * 4
for k_, v_ in pi.items(): piinv[v_] = k_
M = []
for q in Q:
    c = q
    for _ in range(5): c = Fmove(c)
    M.append(Qi[relabel(c, piinv)])
def compose(p, q): return tuple(p[q[i]] for i in range(len(q)))   # p after q
rot = {tuple(range(deg))}; x = tuple(range(deg))
for _ in range(deg): x = compose(tuple(M), x); rot.add(x)
J = [sum(len(cv.comps(q, x_, y_)) for (x_, y_) in PAIRS) % 2 for q in Q]

par = {w0: None}; dq = deque([w0])
while dq:
    w = dq.popleft()
    for u in Gam[w]:
        if u not in par: par[u] = w; dq.append(u)
def path_to(w):
    p = []
    while w is not None: p.append(w); w = par[w]
    return p[::-1]
def transport(walk):
    out = []
    for q in Q:
        c = q
        for w2 in walk[1:]: c = LIFT[(c, w2)]
        out.append(Qi[c])
    return tuple(out)

# undirected edge labels: Ueno's operation names (U,V,W,Z,R,P,F,Q of (4.4)) seen from each end, plus the types of the ends
OPN = {"U": ("ra", (0, 1, 2)), "V": ("ab", (1, 3)), "W": ("ad", (1, 4)), "Z": ("bd", (3, 4)),
       "R": ("rb", (0,)), "P": ("rb", (2, 3)), "F": ("rd", (2,)), "Q": ("rd", (0, 4))}
def opname(w, u):
    i, r_, a_, b_, d_ = letters(w); L = {"r": r_, "a": a_, "b": b_, "d": d_}
    for nm, (pr, sup) in OPN.items():
        x, y = L[pr[0]], L[pr[1]]; l = list(w)
        for o in sup: l[(i + o) % 5] = x + y - w[(i + o) % 5]
        if tuple(l) == u: return nm
def lab(w, u, fine):
    a1, a2 = opname(w, u), opname(u, w)
    base = tuple(sorted((a1, a2)))
    return base + (tuple(sorted((wtype(w), wtype(u)))),) if fine else base

rows = []
for w in X:
    for u in Gam[w]:
        if w < u and par.get(u) != w and par.get(w) != u:
            walk = path_to(w) + path_to(u)[::-1]
            g = transport(walk)
            eta = int(J[g[0]] != J[0]); eps = int(g not in rot)
            edges = [(walk[j], walk[j + 1]) for j in range(len(walk) - 1)]
            rows.append((edges, eta, eps, sum(wtype(a_) != wtype(b_) for a_, b_ in edges) % 2))
print("fundamental cycles:", len(rows), " eps nontrivial on", sum(r_[2] for r_ in rows), " eta nontrivial on", sum(r_[1] for r_ in rows))
print("[computed] eta = (number of type-changing edges) mod 2 on every cycle:", all(r_[1] == r_[3] for r_ in rows))

def solve_gf2(A, bvec):
    """is A f = b solvable over GF(2)?  A: list of rows (sets of column ids)"""
    piv = {}
    for row, rhs in zip(A, bvec):
        row = set(row)
        while row:
            p = min(row)
            if p in piv: prow, prhs = piv[p]; row ^= prow; rhs ^= prhs
            else: piv[p] = (row, rhs); break
        else:
            if rhs: return False
    return True
for fine in (False, True):
    labels = sorted({lab(w, u, fine) for w in X for u in Gam[w]})
    li = {l_: k for k, l_ in enumerate(labels)}
    A = []
    for edges, eta, eps, _ in rows:
        cnt = {}
        for a_, b_ in edges:
            k = li[lab(a_, b_, fine)]; cnt[k] = cnt.get(k, 0) ^ 1
        A.append({k for k, v in cnt.items() if v})
    for nm, idx in (("eta", 1), ("eps", 2)):
        ok = solve_gf2(A, [r_[idx] for r_ in rows])
        print(f"[computed] {nm} = sum of a function of the edge label ({'op names + end types' if fine else 'op names'},"
              f" {len(labels)} labels) mod 2: {ok}")

# explicit formulas: brute force over all functions of the coarse labels (6 labels -> 64 functions)
labels = sorted({lab(w, u, False) for w in X for u in Gam[w]}); li = {l_: k for k, l_ in enumerate(labels)}
cnts = []
for edges, eta, eps, _ in rows:
    v = [0] * len(labels)
    for a_, b_ in edges: v[li[lab(a_, b_, False)]] ^= 1
    cnts.append(v)
for nm, idx in (("eta", 1), ("eps", 2)):
    sols = [f for f in itertools.product((0, 1), repeat=len(labels))
            if all(sum(f[k] * v[k] for k in range(len(labels))) % 2 == r_[idx] for v, r_ in zip(cnts, rows))]
    print(f"[computed] {nm}: edge-label functions that work:", [{"".join(l_): f[k] for k, l_ in enumerate(labels) if f[k]} for f in sols])
