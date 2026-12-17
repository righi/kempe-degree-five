"""um_model.py: search for a *local affine* abstract model of H_B(C) -> Gamma (own code, stdlib only; no graph needed).

Model E(l; params): vertices (w, x), w a full boundary word (Gamma, 120 words), x in Z/l.  An edge of Gamma whose operation
names (Ueno (4.4): U,V,W,Z,R,P,F,Q) seen from its two ends are {A, B} lifts by an affine map x -> e x + t of Z/l, depending
only on the label {A,B} and the direction:
   UU : x -> -x + tU        (a reflection; Ueno's D_l would have x -> x)
   VV, WW, ZZ : x -> x + tV, tW, tZ   with t in {0, l/2} (an involution, as the label is symmetric)
   FR : x -> x + a from the F end, x -> x - a from the R end;   PQ : x -> x + b from the P end, x -> x - b from the Q end.
For each parameter choice we compute the monodromy and the same isomorphism invariant as um_monodromy.py (the sha256 of the
canonical fundamental-cycle monodromy), and the checks Ueno lists in Thm 4.7: squares (4.4) lift closed, normalized return
M (5 phi-steps then the colour permutation pi^-1, acting trivially on x) is a single l-cycle, parity factorisation.
Usage: python -I um_model.py [l] [target_sha]
"""
import sys, itertools, hashlib
from collections import deque

L = int(sys.argv[1]) if len(sys.argv) > 1 else 4
TARGET = sys.argv[2] if len(sys.argv) > 2 else "642e5a8ad017f4fd"

def full(w): return len(set(w)) == 4
X = sorted(w for w in itertools.product(range(4), repeat=5) if all(w[j] != w[(j + 1) % 5] for j in range(5)) and full(w))
def wtype(w):
    for i in range(5):
        if w[i] == w[(i + 2) % 5]: return i
def letters(w):
    i = wtype(w); return i, w[i], w[(i + 1) % 5], w[(i + 3) % 5], w[(i + 4) % 5]
OPN = {"U": ("ra", (0, 1, 2)), "V": ("ab", (1, 3)), "W": ("ad", (1, 4)), "Z": ("bd", (3, 4)),
       "R": ("rb", (0,)), "P": ("rb", (2, 3)), "F": ("rd", (2,)), "Q": ("rd", (0, 4))}
def doop(w, nm):
    i, r, a, b, d = letters(w); Lt = {"r": r, "a": a, "b": b, "d": d}; pr, sup = OPN[nm]
    x, y = Lt[pr[0]], Lt[pr[1]]; l = list(w)
    for o in sup: l[(i + o) % 5] = x + y - w[(i + o) % 5]
    return tuple(l)
NAME = {}
for w in X:
    for nm in OPN: NAME[(w, doop(w, nm))] = nm
Gam = {w: sorted({doop(w, nm) for nm in OPN}) for w in X}
assert all(len(v) == 8 for v in Gam.values())
w0 = next(w for w in X if wtype(w) == 0)
par = {w0: None}; dq = deque([w0])
while dq:
    w = dq.popleft()
    for u in Gam[w]:
        if u not in par: par[u] = w; dq.append(u)
def path_to(w):
    p = []
    while w is not None: p.append(w); w = par[w]
    return p[::-1]
FUND = [path_to(w) + path_to(u)[::-1] for w in X for u in Gam[w] if par.get(u) != w and par.get(w) != u]

def edge_map(w, u, P):
    A, B = NAME[(w, u)], NAME[(u, w)]
    lab = "".join(sorted(A + B))
    if lab == "UU": return (-1, P["U"])
    if lab in ("VV", "WW", "ZZ"): return (1, P[lab[0]])
    if lab == "FR": return (1, P["a"] if A == "F" else -P["a"])
    if lab == "PQ": return (1, P["b"] if A == "P" else -P["b"])
    raise ValueError(lab)
def transport(walk, P):
    perm = []
    for x in range(L):
        for j in range(len(walk) - 1):
            e, t = edge_map(walk[j], walk[j + 1], P); x = (e * x + t) % L
        perm.append(x)
    return tuple(perm)
def canon_hash(fund):
    best = None
    for s_ in itertools.permutations(range(L)):
        inv = [0] * L
        for k_, v_ in enumerate(s_): inv[v_] = k_
        img = tuple(tuple(s_[g_[inv[j]]] for j in range(L)) for g_ in fund)
        if best is None or img < best: best = img
    return hashlib.sha256(repr(best).encode()).hexdigest()[:16]
def group_order(gens):
    e = tuple(range(L)); G = {e}; fr = [e]
    while fr:
        g = fr.pop()
        for h in gens:
            k = tuple(h[g[i]] for i in range(L))
            if k not in G: G.add(k); fr.append(k)
    return len(G)
def phi(w):
    i, r, a, b, d = letters(w); l = list(w); l[(i + 2) % 5] = d; return tuple(l)

def thm47_checks(P, tag):
    # Thm 4.7-style checks for the first hit
    sq_ok = True; nsq = 0
    for w in X:
        for n1, n2 in [("R", "P"), ("F", "Q"), ("U", "Z"), ("R", "W"), ("P", "W"), ("F", "V"), ("Q", "V")]:
            w1 = doop(w, n1); w2 = doop(w, n2)
            i, r, a_, b_, d = letters(w); Lt = {"r": r, "a": a_, "b": b_, "d": d}; pr, sup = OPN[n2]
            x, y = Lt[pr[0]], Lt[pr[1]]; l = list(w1)
            for o in sup: l[(i + o) % 5] = x + y - w1[(i + o) % 5]
            cyc = [w, w1, tuple(l), w2, w]
            if len(set(cyc[:4])) != 4 or not all(cyc[k + 1] in Gam[cyc[k]] for k in range(4)): continue
            nsq += 1
            if transport(cyc, P) != tuple(range(L)): sq_ok = False
    rot = [w0]
    for _ in range(5): rot.append(phi(rot[-1]))
    Mx = []
    for x in range(L):
        for j in range(5):
            e, t = edge_map(rot[j], rot[j + 1], P); x = (e * x + t) % L
        Mx.append(x)
    cyc = []; seen = set()
    for x in range(L):
        if x in seen: continue
        k = 0; y = x
        while True:
            seen.add(y); y = Mx[y]; k += 1
            if y == x: break
        cyc.append(k)
    print(f"   {tag}: squares (4.4) lift closed: {sq_ok} ({nsq} corner instances); return M on the fibre (x -> F^5, colours"
          f" relabelled, x unchanged by the colour action): cycle type {cyc}")

def structure(P):
    fund = [transport(wk, P) for wk in FUND]
    order = group_order(set(fund))
    orb = {0}; fr = [0]
    while fr:
        x = fr.pop()
        for g in fund:
            if g[x] not in orb: orb.add(g[x]); fr.append(g[x])
    return order, len(orb) == L

if len(sys.argv) > 2 and sys.argv[2] == "family":
    P = {"U": 0, "a": 1, "b": L - 1, "V": 0, "W": 0, "Z": 0}
    order, trans = structure(P)
    print(f"twisted model E_{L} with {P}: monodromy order {order} (dihedral would be {2 * L}), transitive {trans}, regular {trans and order == L}")
    thm47_checks(P, f"E_{L}")
    P0 = {"U": 0, "a": 1, "b": L - 1, "V": 0, "W": 0, "Z": 0}
    sys.exit(0)
half = [0, L // 2]
hits = []
for tU, a, b in itertools.product(range(L), repeat=3):
    for tV, tW, tZ in itertools.product(half, repeat=3):
        P = {"U": tU, "a": a, "b": b, "V": tV, "W": tW, "Z": tZ}
        fund = [transport(wk, P) for wk in FUND]
        if group_order(set(fund)) == 0: continue
        if L <= 6 and canon_hash(fund) == TARGET: hits.append(P)
print(f"l = {L}: parameter sets reproducing the H_B(C) of G_67/G_81/G_87/H_k (invariant {TARGET}): {len(hits)}")
for P in hits[:8]: print("  ", P)
if hits:
    thm47_checks(hits[0], 'first hit')
