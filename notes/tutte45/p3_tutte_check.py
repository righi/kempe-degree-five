"""p3_tutte_check.py: Paper III v2 check in Tutte's (1948) terms (standard library only).

Usage: python -I p3_tutte_check.py WITNESS   (anc/witness81.txt or anc/witness87.txt)

Dual reading: regions = vertices of G - v, P = region of v, ring F_m = r_{m} (r_m = vertex m+1, the cyclic order of
the witness), or the reverse orientation F_m = r_{-m}.  A colouring = partition into four colour classes (up to names).
Type II = all four colours on the ring.  For a type-II colouring Z: the norm is the pair of ring regions of equal colour,
the apex the ring region between them (F_i, norm {F_{i+1}, F_{i+4}}); G(Z) = dyad of colours {c(F_{i+1}), c(F_{i+2})};
g(Z) = its chain through F_{i+1} (must contain F_{i+2}), h(Z) = its chain through F_{i+4}.  A lambda-operation =
exchange on a subset Lambda of the chains of G(Z) with g in Lambda, h not in Lambda.
Checks: class = 20, all type II; per member and orientation: apex, norm, number of chains of G(Z), g contains F_{i+2},
g != h, all lambda-operations (all admissible Lambda) and their results, apex advance (+3), Heawood (Tutte Thm III):
every Kempe chain containing both norm regions contains the apex; the paper's step t_k -> t_{k+1} (Prop. 4.1(2): switch
of the pair {x, c(r_{i+3})}) equals lambda; Kittell's alpha (switch of the B_L-D chain; with left/right exchanged,
B_L = r_j, D = r_{j+3}) equals lambda up to names and which chain it switches; lambda-circuit length; V-vectors.
"""
import sys, itertools
from collections import deque

path = sys.argv[1]
n = None; E = []; C = []
for line in open(path, encoding="ascii"):
    p = line.split()
    if not p or p[0].startswith("#"): continue
    if p[0] == "V": n = int(p[1])
    elif p[0] == "E": E.append((int(p[1]), int(p[2])))
    elif p[0] == "C": C.append((p[2], p[3]))
if n is None: n = 1 + max(max(e) for e in E)
adj = [set() for _ in range(n)]
for a, b in E: adj[a].add(b); adj[b].add(a)
v = 0
RING = [1, 2, 3, 4, 5]
assert adj[v] == set(RING)
for k in range(5): assert RING[(k + 1) % 5] in adj[RING[k]]
VV = list(range(1, n))

def norm(col):
    m = {}; out = []
    for x in VV:
        c = col[x]
        if c not in m: m[c] = len(m)
        out.append(m[c])
    return tuple(out)
def todict(t): return dict(zip(VV, t))
def chains(col, c1, c2):
    seen = set(); res = []
    for s in VV:
        if col[s] in (c1, c2) and s not in seen:
            comp = {s}; st = [s]; seen.add(s)
            while st:
                x = st.pop()
                for y in adj[x]:
                    if y != v and y not in seen and col[y] in (c1, c2): seen.add(y); comp.add(y); st.append(y)
            res.append(frozenset(comp))
    return res
def switch(col, S, c1, c2):
    c = dict(col)
    for x in S: c[x] = c1 + c2 - col[x]
    return c

start = norm({i + 1: "abcd".index(ch) for i, ch in enumerate(C[0][1])})
seen = {start}; dq = deque([start])
while dq:
    t = dq.popleft(); col = todict(t)
    for c1, c2 in itertools.combinations(range(4), 2):
        for S in chains(col, c1, c2):
            u = norm(switch(col, S, c1, c2))
            if u not in seen: seen.add(u); dq.append(u)
cls = seen
typeII = all(len({t[x - 1] for x in RING}) == 4 for t in cls)
print(path, "| class size", len(cls), "| all type II:", typeII)

def tutte(t, orient):
    """F_m = RING[(orient*m) % 5]; return apex index i (in F terms), F list, and dict of data."""
    col = todict(t)
    F = [RING[(orient * m) % 5] for m in range(5)]
    cF = [col[f] for f in F]
    i = [m for m in range(5) if cF[(m + 1) % 5] == cF[(m + 4) % 5]]
    assert len(i) == 1
    i = i[0]
    x, y = cF[(i + 1) % 5], cF[(i + 2) % 5]
    ch = chains(col, x, y)
    g = [S for S in ch if F[(i + 1) % 5] in S][0]
    h = [S for S in ch if F[(i + 4) % 5] in S][0]
    return col, F, i, x, y, ch, g, h

def ring_word(t):
    m = {}; s = ""
    for r in RING:
        c = t[r - 1]
        if c not in m: m[c] = "abcd"[len(m)]
        s += m[c]
    return s

# number the class along lambda (orientation +1), from t_0 = first listed colouring
order = [start]
while True:
    col, F, i, x, y, ch, g, h = tutte(order[-1], +1)
    nxt = norm(switch(col, g, x, y))
    if nxt == start: break
    order.append(nxt)
    assert len(order) <= len(cls)
print("lambda-circuit (orientation F_m = r_m) from t_0: length", len(order), "| covers class:", set(order) == cls)
pos = {t: k for k, t in enumerate(order)}
N = len(order)
print("ring words t_0..t_4:", [ring_word(order[k]) for k in range(5)])
# G_81: listed X_j = t_{12j}, Y_j = t_{12j+1}
if len(C) == 10:
    ok = all(pos[norm({i + 1: "abcd".index(ch) for i, ch in enumerate(C[2 * j][1])})] == (12 * j) % 20 and
             pos[norm({i + 1: "abcd".index(ch) for i, ch in enumerate(C[2 * j + 1][1])})] == (12 * j + 1) % 20 for j in range(5))
    print("listed X_j = t_{12j}, Y_j = t_{12j+1}:", ok)

allok = True
print("k | apex r | norm r | dyad chains | |g| |h| | #Lambda | lambda(t_k) | step(Prop 4.1(2)) | alpha(LR exch.) chain | heawood | rev-orient lambda")
for k, t in enumerate(order):
    col, F, i, x, y, ch, g, h = tutte(t, +1)
    apex = F[i]; nrm = (F[(i + 1) % 5], F[(i + 4) % 5])
    okg = F[(i + 2) % 5] in g and g != h
    others = [S for S in ch if S not in (g, h)]
    res = set()
    for r in range(len(others) + 1):
        for sub in itertools.combinations(others, r):
            c = col
            for S in (g,) + sub: c = switch(c, S, x, y)
            res.add(norm(c))
    lam = norm(switch(col, g, x, y))
    _, F2, i2, _, _, _, _, _ = tutte(lam, +1)
    adv = (i2 - i) % 5
    # paper step: repeated colour on r_j, r_{j+2} (indices in RING), switch pair {xx, c(r_{j+3})}, either chain
    rc = [col[r] for r in RING]
    j = [q for q in range(5) if rc[q] == rc[(q + 2) % 5]][0]
    xx, cc = rc[j], rc[(j + 3) % 5]
    pch = chains(col, xx, cc)
    step = {norm(switch(col, S, xx, cc)) for S in pch}
    # Kittell alpha with left/right exchanged: A = r_{j+1}, B_L = r_j, D = r_{j+3}: switch BD-chain of B_L
    BL, D = RING[j], RING[(j + 3) % 5]
    ach = [S for S in chains(col, rc[j], col[D]) if BL in S][0]
    alpha = norm(switch(col, ach, rc[j], col[D]))
    which = "g" if ach == g else ("h" if ach == h else "other")
    # Heawood / Tutte Thm III: every Kempe chain containing both norm regions contains the apex
    hw = True
    for c1, c2 in itertools.combinations(range(4), 2):
        for S in chains(col, c1, c2):
            if nrm[0] in S and nrm[1] in S and apex not in S: hw = False
    # reverse orientation
    colr, Fr, ir, xr, yr, chr_, gr, hr = tutte(t, -1)
    lamr = norm(switch(colr, gr, xr, yr))
    ok = (okg and len(ch) == 2 and res == {lam} and adv == 3 and step == {lam} and pos[lam] == (k + 1) % N
          and alpha == lam and hw and len(chr_) == 2 and pos[lamr] == (k - 1) % N)
    allok &= ok
    print("t_%-2d| r_%d | r_%d,r_%d | %d | %d %d | %d | t_%d (apex +%d) | %s | %s | %s | t_%d | %s" % (
        k, RING.index(apex), RING.index(nrm[0]), RING.index(nrm[1]), len(ch), len(g), len(h), 2 ** len(others),
        pos[lam], adv, "= lambda" if step == {lam} else "DIFFERS", which + (" (=lambda)" if alpha == lam else " DIFFERS"),
        hw, pos[lamr], "OK" if ok else "FAIL"))
print("every step is a lambda-operation with Lambda = {g(Z)} (the only admissible Lambda), apex +3, one circuit:", allok)

# V-vectors: v_i = 1 iff region R lies in the apex class A_i of t_i
apexclass = []
for t in order:
    col, F, i, *_ = tutte(t, +1)
    a = col[F[i]]
    apexclass.append({r for r in VV if col[r] == a})
Vv = {r: tuple(int(r in apexclass[q]) for q in range(N)) for r in VV}
def Q(vec, s): return vec[-s:] + vec[:-s] if s else vec
per4 = [r for r in VV if Q(Vv[r], 4) == Vv[r]]
print("regions R with Q^4 V(R) = V(R):", per4, "| number", len(per4))
for r in per4: print("  V(%d) =" % r, "".join(map(str, Vv[r])))
for r in RING: print("  ring V(r_%d) =" % RING.index(r), "".join(map(str, Vv[r])))
per = {}
for r in VV:
    p = min(s for s in range(1, N + 1) if N % s == 0 and Q(Vv[r], s) == Vv[r])
    per[p] = per.get(p, 0) + 1
print("minimal period of V(R) over all regions:", dict(sorted(per.items())))
zero = [r for r in VV if sum(Vv[r]) == 0]
print("regions never in an apex class:", len(zero))
sys.exit(0 if allok else 1)
