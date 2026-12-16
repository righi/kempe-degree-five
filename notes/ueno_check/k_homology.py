"""k_homology.py: rebuild Ueno's commutation complex K (Section 4.2, squares (4.4)) on Gamma and compute
Betti numbers and ranks of the boundary maps mod several primes (own code; partial check of Computation 4.6)."""
import itertools
def full(w): return len(set(w)) == 4
X = [w for w in itertools.product(range(4), repeat=5) if all(w[j] != w[(j + 1) % 5] for j in range(5)) and full(w)]
def wtype(w):
    for i in range(5):
        if w[i] == w[(i + 2) % 5]: return i
def letters(w):
    i = wtype(w); return i, w[i], w[(i + 1) % 5], w[(i + 3) % 5], w[(i + 4) % 5]
# operations named at a type-zero word: (colour-letter pair, support offsets)
OPN = {"U": ("ra", (0, 1, 2)), "V": ("ab", (1, 3)), "W": ("ad", (1, 4)), "Z": ("bd", (3, 4)),
       "R": ("rb", (0,)), "P": ("rb", (2, 3)), "F": ("rd", (2,)), "Q": ("rd", (0, 4))}
def absop(w, name):
    """absolute form (colour pair, absolute positions) of the named operation at w"""
    i, r, a, b, d = letters(w); L = {"r": r, "a": a, "b": b, "d": d}
    p, sup = OPN[name]
    return (frozenset((L[p[0]], L[p[1]])), frozenset((i + o) % 5 for o in sup))
def doabs(w, op):
    (x, y), pos = tuple(op[0]), op[1]; l = list(w)
    for p in pos: l[p] = x + y - w[p]
    return tuple(l)
Gam = {}
for w in X:
    Gam[w] = {doabs(w, absop(w, nm)) for nm in OPN}
edges = sorted({tuple(sorted((w, u))) for w in X for u in Gam[w]})
eidx = {e: k for k, e in enumerate(edges)}
assert len(edges) == 480
CORNERS = [("R", "P"), ("F", "Q"), ("U", "Z"), ("R", "W"), ("P", "W"), ("F", "V"), ("Q", "V")]
squares = {}
bad = 0
for w in X:
    for (n1, n2) in CORNERS:
        o1, o2 = absop(w, n1), absop(w, n2)
        w1 = doabs(w, o1); w2 = doabs(w, o2); w12 = doabs(w1, o2); w21 = doabs(w2, o1)
        cyc = [w, w1, w12, w2]
        ok = (w12 == w21 and len(set(cyc)) == 4 and all(u in X for u in cyc)
              and all(cyc[(k + 1) % 4] in Gam[cyc[k]] for k in range(4)))
        if not ok: bad += 1; continue
        key = frozenset(frozenset((cyc[k], cyc[(k + 1) % 4])) for k in range(4))
        squares.setdefault(key, cyc)
print("words", len(X), "edges", len(edges), "distinct squares", len(squares), "corner failures", bad)
def bd2(cyc):
    v = {}
    for k in range(4):
        a, b = cyc[k], cyc[(k + 1) % 4]
        e = tuple(sorted((a, b))); s = 1 if (a, b) == e else -1
        v[eidx[e]] = v.get(eidx[e], 0) + s
    return v
vidx = {w: k for k, w in enumerate(X)}
D1 = [{vidx[e[0]]: -1, vidx[e[1]]: 1} for e in edges]          # columns = edges
D2 = [bd2(c) for c in squares.values()]                          # columns = squares
# d1 d2 = 0
for col in D2:
    acc = {}
    for e, s in col.items():
        for v, t in D1[e].items(): acc[v] = acc.get(v, 0) + s * t
    assert all(x == 0 for x in acc.values())
def rank_mod(cols, p):
    rows = {}  # pivot -> reduced column
    r = 0
    for col in cols:
        c = {k: v % p for k, v in col.items() if v % p}
        while c:
            piv = max(c)
            if piv in rows:
                pc = rows[piv]; f = c[piv] * pow(pc[piv], -1, p) % p
                for k, v in pc.items():
                    nv = (c.get(k, 0) - f * v) % p
                    if nv: c[k] = nv
                    else: c.pop(k, None)
            else:
                rows[piv] = c; r += 1; break
    return r
for p in (2, 3, 5, 7, 11, 1000003):
    r1 = rank_mod(D1, p); r2 = rank_mod(D2, p)
    print(f"p={p}: rank d1 {r1}, rank d2 {r2}, b1 = {len(edges) - r1 - r2}, b2 = {len(D2) - r2}")
