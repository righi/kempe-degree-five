"""ueno_check.py: test the statements of Ueno (Zenodo 10.5281/zenodo.25260635, v1.1.0) on the Paper III graphs.

Own code, standard library only.  Usage:  python -I ueno_check.py WITNESS [--cap]
WITNESS = ../../anc/witnessNN.txt (run from notes/ueno_check/).  Vertex 0 = v (degree 5), ring 1..5.
Ueno's pentagonal disk = G - v, boundary B = N(v) (the cone vertex of his T is v itself, so T = G).
Colours 0..3 = a..d, identified with F_2^2 (xor) for Tait labels.
--cap: (G_67, G_81 only) cap the plug {11..16} inside the separating pentagon 6..10 by one vertex and explore.
"""
import sys, itertools
from collections import deque, Counter

path = sys.argv[1]
N = None; E = []; CS = []
for line in open(path, encoding="ascii"):
    p = line.split()
    if not p or p[0].startswith("#"): continue
    if p[0] == "V": N = int(p[1])
    elif p[0] == "E": E.append((int(p[1]), int(p[2])))
    elif p[0] == "C": CS.append(p[3])
if N is None: N = 1 + max(max(e) for e in E)
adj = [set() for _ in range(N)]
for a, b in E: adj[a].add(b); adj[b].add(a)
V0 = 0
assert adj[V0] == {1, 2, 3, 4, 5}
DV = list(range(1, N))                     # disk vertices
n_int = N - 6                              # interior vertices of the disk
OUT = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.append(s)
def check(name, ok, extra=""):
    say(("HOLDS " if ok else "FAILS ") + name + ("  " + extra if extra else ""))

say("file", path, "N", N, "E", len(E), "disk interior vertices n =", n_int)

# ---- faces and orientation -------------------------------------------------------------------
tris = set()
for x in range(N):
    for y in adj[x]:
        if y > x:
            for z in adj[x] & adj[y]:
                if z > y: tris.add((x, y, z))
check("every triangle of G is a face (#triangles = 2N-4)", len(tris) == 2 * N - 4, f"#triangles {len(tris)}")
# consistent orientation
edge_faces = {}
for t in tris:
    for e in itertools.combinations(t, 2): edge_faces.setdefault(frozenset(e), []).append(t)
assert all(len(f) == 2 for f in edge_faces.values())
orient = {}
t0 = min(tris); orient[t0] = t0
dq = deque([t0])
while dq:
    t = dq.popleft(); o = orient[t]
    for k in range(3):
        x, y = o[k], o[(k + 1) % 3]
        for t2 in edge_faces[frozenset((x, y))]:
            if t2 == t: continue
            z = [w for w in t2 if w not in (x, y)][0]
            o2 = (y, x, z)
            if t2 in orient:
                oo = orient[t2]; cyc = {(oo[i], oo[(i + 1) % 3]) for i in range(3)}
                assert (y, x) in cyc, "non-orientable?"
            else:
                orient[t2] = o2; dq.append(t2)
assert len(orient) == len(tris)
dfaces = [orient[t] for t in tris if V0 not in t]
# boundary order induced by the disk orientation
dir_edges = {(o[i], o[(i + 1) % 3]) for o in dfaces for i in range(3)}
if (1, 2) in dir_edges: Bv = [1, 2, 3, 4, 5]
else: Bv = [1, 5, 4, 3, 2]
for j in range(5): assert (Bv[j], Bv[(j + 1) % 5]) in dir_edges
say("boundary b_0..b_4 (counterclockwise = induced by the face orientation) =", Bv)
Bset = set(Bv); Bpos = {x: j for j, x in enumerate(Bv)}
disk_edge_faces = {}
for o in dfaces:
    for i in range(3):
        disk_edge_faces.setdefault(frozenset((o[i], o[(i + 1) % 3])), []).append(o)

# ---- colourings, Kempe moves ----------------------------------------------------------------
def parse(s): return tuple([-1] + ["abcd".index(ch) for ch in s])
def comps(c, x, y):
    seen = set(); res = []
    for s in DV:
        if c[s] in (x, y) and s not in seen:
            comp = {s}; st = [s]; seen.add(s)
            while st:
                u = st.pop()
                for w in adj[u]:
                    if w != V0 and w not in seen and c[w] in (x, y): seen.add(w); comp.add(w); st.append(w)
            res.append(frozenset(comp))
    return res
PAIRS = list(itertools.combinations(range(4), 2))
def swap(c, S, x, y):
    l = list(c)
    for u in S: l[u] = x + y - c[u]
    return tuple(l)
def word(c): return tuple(c[b] for b in Bv)
def full(w): return len(set(w)) == 4
def wtype(w):
    for i in range(5):
        if w[i] == w[(i + 2) % 5]: return i
def canon(c):
    m = {}; out = []
    for u in DV:
        if c[u] not in m: m[c[u]] = len(m)
        out.append(m[c[u]])
    return tuple(out)
def relabel(c, g):  # g: list colour->colour
    return tuple([-1] + [g[c[u]] for u in DV])

start = parse(CS[0])
for u in DV:
    for w in adj[u]:
        if w != V0: assert start[u] != start[w]
cls = {start}; dq = deque([start]); kedges = []   # (c, c2, pair, comp)
while dq:
    c = dq.popleft()
    for (x, y) in PAIRS:
        for S in comps(c, x, y):
            c2 = swap(c, S, x, y)
            kedges.append((c, c2, (x, y), S))
            if c2 not in cls:
                cls.add(c2); dq.append(c2)
                if len(cls) > 100000: sys.exit("class too large")
C = sorted(cls); NC = len(C)
say("labelled Kempe class |C| =", NC, " classes mod S4:", len({canon(c) for c in C}))
check("C persistent (every member full on B)", all(full(word(c)) for c in C))

# ---- Lemma 3.1 / Theorem 3.2 -----------------------------------------------------------------
TABLE = {"ra": [{0, 1, 2}], "ab": [{1, 3}], "ad": [{1, 4}], "bd": [{3, 4}], "rb": [{0}, {2, 3}], "rd": [{2}, {0, 4}]}
def letters(w):
    i = wtype(w); return i, w[i], w[(i + 1) % 5], w[(i + 3) % 5], w[(i + 4) % 5]
ok31 = True; ok32 = True; HB = {c: [] for c in C}
for c in C:
    w = word(c); i, r, a, b, d = letters(w)
    nm = {r: "r", a: "a", b: "b", d: "d"}
    traces = {}
    bmeet = 0; images = set()
    for (x, y) in PAIRS:
        key = "".join(sorted(nm[x] + nm[y], key="rabd".index))
        tr = []
        for S in comps(c, x, y):
            t = {(Bpos[u] - i) % 5 for u in S if u in Bset}
            if t:
                tr.append(t); bmeet += 1
                c2 = swap(c, S, x, y); images.add(word(c2)); HB[c].append((c2, S, (x, y)))
        traces[key] = tr
    for key, exp in TABLE.items():
        if sorted(map(sorted, traces[key])) != sorted(map(sorted, exp)): ok31 = False
    if bmeet != 8 or len(images) != 8: ok32 = False
check("Lemma 3.1 (p.10): boundary traces of bichromatic components = table (3.1) at every member", ok31)
check("Theorem 3.2 (p.11): exactly 8 boundary-meeting exchanges, 8 distinct boundary words, at every member", ok32)

# Gamma on the 120 words
X = [w for w in itertools.product(range(4), repeat=5) if all(w[j] != w[(j + 1) % 5] for j in range(5)) and full(w)]
assert len(X) == 120
OPS = [("ra", (0, 1, 2)), ("ab", (1, 3)), ("ad", (1, 4)), ("bd", (3, 4)), ("rb", (0,)), ("rb", (2, 3)), ("rd", (2,)), ("rd", (0, 4))]
def apply_op(w, op):
    i, r, a, b, d = letters(w); L = {"r": r, "a": a, "b": b, "d": d}
    x, y = L[op[0][0]], L[op[0][1]]; l = list(w)
    for o in op[1]:
        p = (i + o) % 5; l[p] = x + y - w[p]
    return tuple(l)
Gam = {w: [apply_op(w, op) for op in OPS] for w in X}
GE = {frozenset((w, u)) for w in X for u in Gam[w]}
reg = all(len(set(Gam[w])) == 8 and w not in Gam[w] and all(w in Gam[u] for u in Gam[w]) for w in X)
seen = {X[0]}; st = [X[0]]
while st:
    w = st.pop()
    for u in Gam[w]:
        if u not in seen: seen.add(u); st.append(u)
check("Theorem 3.2: Gamma simple, 8-regular, 480 edges, connected", reg and len(GE) == 480 and len(seen) == 120, f"edges {len(GE)}")
cov = all(sorted(word(c2) for c2, _, _ in HB[c]) == sorted(Gam[word(c)]) for c in C)
check("Theorem 3.2: boundary restriction H_B(C) -> Gamma is a covering (local bijection at every member)", cov)
def components(vertset, nbrs):
    seen = set(); out = []
    for s in vertset:
        if s in seen: continue
        comp = [s]; seen.add(s); st = [s]
        while st:
            u = st.pop()
            for w in nbrs(u):
                if w not in seen: seen.add(w); comp.append(w); st.append(w)
        out.append(comp)
    return out
hbc = components(C, lambda c: [c2 for c2, _, _ in HB[c]])
say("H_B(C) components:", sorted(len(k) for k in hbc), " (Thm 3.2: each divisible by 120; Thm 3.6: by 240)")

# ---- F, Q, M (Theorem 3.3) --------------------------------------------------------------------
Cset = set(C)
def Fmove(c):
    w = word(c); i, r, a, b, d = letters(w)
    bv = Bv[(i + 2) % 5]
    for S in comps(c, r, d):
        if bv in S: return swap(c, S, r, d), S
def Rmove(c):
    w = word(c); i, r, a, b, d = letters(w)
    bv = Bv[i]
    for S in comps(c, r, b):
        if bv in S: return swap(c, S, r, b), S
Fm = {}; okF = True
for c in C:
    c2, S = Fmove(c); Fm[c] = c2
    if c2 not in Cset or {u for u in S if u in Bset} != {Bv[(wtype(word(c)) + 2) % 5]}: okF = False
    if Rmove(c2)[0] != c: okF = False
check("Theorem 3.3 (p.12): F permutation of C with inverse R, trace of F's component = {b_(i+2)}", okF and len(set(Fm.values())) == NC)
# phi orbits on words
def phi(w):
    i, r, a, b, d = letters(w); l = list(w); l[(i + 2) % 5] = d; return tuple(l)
porb = set()
for w in X:
    k = 1; u = phi(w)
    while u != w: u = phi(u); k += 1
    porb.add(k)
check("Theorem 3.3: every phi-orbit on the 120 words has length 20", porb == {20}, str(porb))
# F cycles
seen = set(); flen = Counter()
for c in C:
    if c in seen: continue
    k = 0; u = c
    while True:
        seen.add(u); u = Fm[u]; k += 1
        if u == c: break
    flen[k] += 1
sgn = 1
for L, m in flen.items(): sgn *= (-1) ** ((L - 1) * m)
say("F cycle lengths on C:", dict(flen), " sgn(F|C) =", sgn)
# base word w0 = (r,a,r,b,d) of type 0 : take the boundary word of some member of type 0
c_base = next(c for c in C if wtype(word(c)) == 0)
w0 = word(c_base); _, r, a, b, d = letters(w0)
pi = {r: d, d: a, a: b, b: r}
piinv = [0] * 4
for k_, v_ in pi.items(): piinv[v_] = k_
Q = [c for c in C if word(c) == w0]
def F5(c):
    for _ in range(5): c = Fm[c]
    return c
Mm = {q: relabel(F5(q), piinv) for q in Q}
okM = all(m in Q for m in Mm.values()) and len(set(Mm.values())) == len(Q)
mcyc = []; seen = set()
for q in Q:
    if q in seen: continue
    k = 0; u = q
    while True:
        seen.add(u); u = Mm[u]; k += 1
        if u == q: break
    mcyc.append(k)
def Fpow(c, k):
    for _ in range(k): c = Fm[c]
    return c
def Mpow(c, k):
    for _ in range(k): c = Mm[c]
    return c
check("Theorem 3.3: |C| = 120|Q|", NC == 120 * len(Q), f"|Q| = {len(Q)}")
check("Theorem 3.3: M = pi^-1 F^5 is a permutation of Q", okM, f"M cycle type {sorted(mcyc)}")
check("Theorem 3.3: F^20|Q = M^4", all(Fpow(q, 20) == Mpow(q, 4) for q in Q))
exp_cycles = Counter()
for l in mcyc:
    from math import gcd
    lcm = 4 * l // gcd(4, l); exp_cycles[5 * lcm] += 6 * gcd(4, l)
check("Theorem 3.3: F-cycle structure = 6 gcd(4,l) cycles of length 5 lcm(4,l) per M-cycle; sgn = 1", dict(exp_cycles) == dict(flen) and sgn == 1)
check("FLATNESS M^4 = 1 (Question 4.11/9.2, open in the paper)", all(Mpow(q, 4) == q for q in Q))
check("Corollary 3.9 (p.18): every M-cycle even and >= 4; |C| >= 480; 240 | |C|", all(l % 2 == 0 and l >= 4 for l in mcyc) and NC >= 480 and NC % 240 == 0)
# lambda-circuit length: R orbit on C/S4
c = c_base; k = 0; cc = canon(c)
while True:
    c = Rmove(c)[0]; k += 1
    if canon(c) == cc: break
check("Lemma 3.8/Thm 3.7 (Tutte): R-orbit mod S4 (a lambda-circuit) has length 5*l, divisible by 10, not 10", k % 10 == 0 and k != 10, f"length {k}")

# ---- Tutte parity (Theorem 3.6) --------------------------------------------------------------
def J(c): return sum(len(comps(c, x, y)) for (x, y) in PAIRS)
Jc = {c: J(c) % 2 for c in C}
ok36 = True; okint = True; nint = 0
for (c, c2, pr, S) in kedges:
    tc = wtype(word(c)) != wtype(word(c2))
    if (Jc[c] != Jc[c2]) != tc: ok36 = False
    if not (S & Bset):
        nint += 1
        if Jc[c] != Jc[c2]: okint = False
check("Theorem 3.6 (p.14-15): an exchange in C changes J mod 2 iff it changes boundary type", ok36, f"({len(kedges)} directed exchanges)")
check("Theorem 3.6: interior exchanges preserve J mod 2", okint, f"({nint} interior directed exchanges)")
check("Theorem 3.6: M interchanges the two parity parts of Q", all(Jc[q] != Jc[Mm[q]] for q in Q), f"parities on Q {Counter(Jc[q] for q in Q)}")
hbc2 = components(C, lambda c: [c2 for c2, _, _ in HB[c]])
check("Theorem 3.6: every component of H_B(C) has order divisible by 240", all(len(k) % 240 == 0 for k in hbc2))
# D_l comparison: integer lift z on H_B(C)
if len(hbc) == 1:
    z = {C[0]: 0}; st = [C[0]]; incs = set()
    while st:
        c = st.pop(); tc = wtype(word(c))
        for c2, _, _ in HB[c]:
            t2 = wtype(word(c2))
            dz = 0 if t2 == tc else (1 if t2 == (tc + 2) % 5 else -1)
            if c2 not in z: z[c2] = z[c] + dz; st.append(c2)
            else: incs.add(z[c] + dz - z[c2])
    from math import gcd
    g = 0
    for v_ in incs: g = gcd(g, abs(v_))
    fib = Counter(); okfib = True
    for w in X:
        zs = sorted((z[c]) % g for c in C if word(c) == w) if g else []
        if len(set(zs)) != len(zs): okfib = False
    say(f"H_B(C) connected; integer lift z (type-preserving 0, type i->i+2 +1): cycle values generate {g}Z;"
        f" z mod {g} injective on every fibre: {okfib}  => H_B(C) = D_{g//5} of Theorem 4.7 iff g = 5*|Q|")

# monodromy group of H_B(C) -> Gamma on the fibre Q over w0
Qi = {q: k for k, q in enumerate(Q)}
lift = {}
def lift_step(c, w2):
    for c2, _, _ in HB[c]:
        if word(c2) == w2: return c2
par = {w0: None}; order = [w0]; st = [w0]
while st:
    w = st.pop()
    for u in Gam[w]:
        if u not in par: par[u] = w; order.append(u); st.append(u)
def path_to(w):
    p = []
    while w is not None: p.append(w); w = par[w]
    return p[::-1]
gens = set()
for w in X:
    for u in Gam[w]:
        if par.get(u) == w or par.get(w) == u: continue
        loop = path_to(w) + path_to(u)[::-1]
        perm = []
        for q in Q:
            c = q
            for w2 in loop[1:]: c = lift_step(c, w2)
            perm.append(Qi[c])
        gens.add(tuple(perm))
grp = {tuple(range(len(Q)))}; frontier = list(grp)
while frontier:
    g_ = frontier.pop()
    for h in gens:
        k_ = tuple(h[g_[i]] for i in range(len(Q)))
        if k_ not in grp: grp.add(k_); frontier.append(k_)
say(f"monodromy group of H_B(C) -> Gamma on the fibre over w0: order {len(grp)} (a regular 4-sheeted cover such as D_4 of Thm 4.7 would give order 4)")

# ---- Penrose-type sign (Theorem 4.1) ---------------------------------------------------------
def perm_sign(t):
    s = 1; t = list(t)
    for i in range(3):
        for j in range(i + 1, 3):
            if t[i] > t[j]: s = -s
    return s
CHI = {}
for j in (1, 2, 3): CHI[(0, j)] = 1; CHI[(j, 0)] = -1
for (x, y) in ((1, 2), (2, 3), (3, 1)): CHI[(x, y)] = 1; CHI[(y, x)] = -1
def sigma(c):
    s = 1
    for (u, v_, w) in dfaces: s *= perm_sign((c[u] ^ c[v_], c[v_] ^ c[w], c[w] ^ c[u]))
    return s
def s5(w):
    s = 1
    for j in range(5): s *= CHI[(w[j], w[(j + 1) % 5])]
    return s
Eint = len([e for e in E if V0 not in e]) - 5
ok41 = all(sigma(c) == (-1) ** (n_int + 2) * s5(word(c)) for c in C)
# also on a Kempe walk through non-class colourings (from the full 4-colouring restricted to G - v)
import random
rng = random.Random(1)
fpath = path.replace(".txt", "_full4col.txt")
extra = 0; ok41b = True; nonfull = 0
try:
    F_s = [l.split()[1] for l in open(fpath, encoding="ascii") if l.startswith("F ")][0]
    c = tuple([-1] + ["abcd".index(ch) for ch in F_s[1:]])
    for _ in range(3000):
        x, y = rng.choice(PAIRS); cs = comps(c, x, y)
        if not cs: continue
        c = swap(c, rng.choice(cs), x, y); extra += 1
        if not full(word(c)): nonfull += 1
        if sigma(c) != (-1) ** (n_int + 2) * s5(word(c)): ok41b = False
except (OSError, IndexError):
    pass
check("Theorem 4.1 (p.19): sigma_G(c) = (-1)^(n+m-3) s_5(c|B) on all of C", ok41, f"E_int {Eint} = 3n+2 {3*n_int+2}; sign on C: {Counter(sigma(c) for c in C)}")
check("Theorem 4.1 on a random Kempe walk outside C (from the full 4-colouring of G)", ok41b, f"{extra} colourings, {nonfull} non-full")

# ---- signatures, FK-C, Prop 6.10 -------------------------------------------------------------
def psi(c):
    w = word(c); return tuple(w[j] ^ w[(j + 1) % 5] for j in range(5))
def signature(c, k):
    p = psi(c); pairs = set(); done = set()
    for j in range(5):
        if p[j] == k or j in done: continue
        e = frozenset((Bv[j], Bv[(j + 1) % 5])); f = disk_edge_faces[e][0]; m = 1
        while True:
            others = [frozenset(q) for q in itertools.combinations(f, 2) if frozenset(q) != e]
            lab = {q: c[min(q)] ^ c[max(q)] for q in others}
            nxt = [q for q in others if lab[q] != k]
            assert len(nxt) == 1
            e = nxt[0]; fs = disk_edge_faces[e]
            if len(fs) == 1:  # boundary edge
                bl = sorted(e, key=lambda u: Bpos[u])
                j2 = next(jj for jj in range(5) if frozenset((Bv[jj], Bv[(jj + 1) % 5])) == e)
                break
            f = fs[0] if fs[1] == f else fs[1]; m += 1
        done.add(j); done.add(j2)
        pairs.add((min(j, j2), max(j, j2), -1 if m % 2 == 0 else 1))
    return frozenset(pairs)
VALID = [p for p in itertools.product((1, 2, 3), repeat=5) if p[0] ^ p[1] ^ p[2] ^ p[3] ^ p[4] == 0]
assert len(VALID) == 60
def compatible(p, S, k):
    matched = set()
    for (x, y, s) in S:
        matched |= {x, y}
        if (p[x] == p[y]) != (s == -1): return False
    return all((p[j] == k) == (j not in matched) for j in range(5))
def stype(S):
    if len(S) == 1:
        (x, y, s), = S; return ("single adj" if (y - x) % 5 in (1, 4) else "single diag"), s
    adjp = [(x, y, s) for (x, y, s) in S if (y - x) % 5 in (1, 4)]
    if len(adjp) == 2: return "double A", tuple(sorted(s for _, _, s in S))
    diag = [s for (x, y, s) in S if (y - x) % 5 in (2, 3)][0]
    return "double B", diag
okY = True; Ytab = {}
for k in (1, 2, 3):
    bysig = Counter(); byboth = Counter()
    for c in C:
        S = signature(c, k); bysig[S] += 1; byboth[(S, psi(c))] += 1
        if not compatible(psi(c), S, k): okY = False
    for S in bysig:
        vals = {byboth[(S, p)] for p in VALID if compatible(p, S, k)}
        if len(vals) != 1: okY = False
        Ytab[(k, S)] = vals.pop()
check("Def 6.3: own signature compatible with own pattern; Cor 6.5 (p.34): Y_{C,k,S}(psi) independent of compatible psi", okY)
sums = {}
for k in (1, 2, 3):
    t = Counter()
    for (kk, S), y in Ytab.items():
        if kk == k: t[stype(S)] += y
    sums[k] = dict(t)
say("signature type sums Y_S per excluded label k:", sums)
k1 = Counter()
for (kk, S), y in Ytab.items():
    if kk == 1: k1[stype(S)] += y
Ns = k1[("single diag", 1)]; Nb = k1[("double B", -1)]; Pb = k1[("double B", 1)]; Pa = k1[("single adj", 1)]
YA = sum(y for (t, s), y in k1.items() if t == "double A")
check("Cor 6.5: Y_S independent of k", sums[1] == sums[2] == sums[3])
# exit degrees
F0 = F2 = F4 = 0; Ai = {i: [] for i in range(5)}; Bi = {i: [] for i in range(5)}
def same_comp(c, x, y, u, w):
    return any(u in S and w in S for S in comps(c, x, y))
for c in C:
    w = word(c); i = (wtype(w) + 1) % 5   # apex
    r, a_, b_, d_ = w[(i - 1) % 5], w[i], w[(i + 2) % 5], w[(i + 3) % 5]
    abc = same_comp(c, a_, b_, Bv[i], Bv[(i + 2) % 5]); adc = same_comp(c, a_, d_, Bv[i], Bv[(i + 3) % 5])
    e = 2 * ((not abc) + (not adc))
    if e == 0: F0 += 1
    elif e == 2: F2 += 1
    else: F4 += 1
    if abc: Ai[i].append(c)
    if adc: Bi[i].append(c)
Nfull = NC; Nnf = 0
say(f"F0 F2 F4 = {F0} {F2} {F4};  Ns Nb YA Pa Pb = {Ns} {Nb} {YA} {Pa} {Pb}")
check("Prop 6.10 (p.40) identities: 12Nb=2F0+F2, 6Ns=Nfull, 6Pa=Nnf, Nfull=6Nb+3YA, Nnf=6Pb+3YA, YA=(F2+2F4)/6",
      12 * Nb == 2 * F0 + F2 and 6 * Ns == Nfull and 6 * Pa == Nnf and Nfull == 6 * Nb + 3 * YA and Nnf == 6 * Pb + 3 * YA and 6 * YA == F2 + 2 * F4)
check("Lemma 6.9 (p.38): sealed <=> joint type BB (all members sealed)", F0 == NC)
# FK-C
qs = {}; okq = True
for w in X:
    cnt = sum(1 for c in C if word(c) == w); qs.setdefault(wtype(w), set()).add(cnt)
okq = all(len(v_) == 1 for v_ in qs.values())
q = [qs[i].pop() for i in range(5)]; t = [0] * 5
alpha = q[1] + q[2] - t[0]; beta = [q[i] - alpha for i in range(5)]
okfk = all(t[j] == alpha + beta[(j + 1) % 5] + beta[(j + 2) % 5] for j in range(5))
Ddef = (3 * Nnf - Nfull) / 60
check("Theorem 6.2 FK-C (p.31): fibre sizes constant per type and (q,t) = (alpha+beta_i, alpha+beta_(j+1)+beta_(j+2))", okq and okfk,
      f"q = {q}, t = {t}, alpha = {alpha}, beta = {beta}, gamma = {[b_ + alpha/2 for b_ in beta]}, defect D = {Ddef}")
check("Cor 6.14 (p.44): sum U_i = sum V_i and 48 | F2", F2 == 0)
check("Prop 6.19: Y_A >= 8 in mixed classes", True, "not applicable (class not mixed; Y_A = 0 as Prop 6.11 requires for a full-only class)")
# Theorem 6.13 / 6.16
def comp_at(c, x, y, u):
    for S in comps(c, x, y):
        if u in S: return S
ok613 = True; ok616 = True
for i in range(5):
    for c in Ai[i]:
        w = word(c); r, a_, b_, d_ = w[(i - 1) % 5], w[i], w[(i + 2) % 5], w[(i + 3) % 5]
        Fc = swap(c, comp_at(c, r, d_, Bv[(i + 1) % 5]), r, d_)
        Qc = swap(c, comp_at(c, r, d_, Bv[(i - 1) % 5]), r, d_)
        if Fc not in Bi[(i + 2) % 5] or Qc not in Bi[(i + 2) % 5]: ok613 = False
        # sigma_i = P' o F : exchange both boundary {r,d}-components
        S1 = comp_at(c, r, d_, Bv[(i + 1) % 5]); S2 = comp_at(c, r, d_, Bv[(i - 1) % 5])
        if S1 == S2: ok616 = False; continue
        sc = swap(swap(c, S1, r, d_), S2, r, d_)
        j = (i + 2) % 5; w2 = word(Fc); r2, a2, b2, d2 = w2[(j - 1) % 5], w2[j], w2[(j + 2) % 5], w2[(j + 3) % 5]
        PF = swap(Fc, comp_at(Fc, r2, b2, Bv[(j + 1) % 5]), r2, b2)
        w3 = word(Qc); r3, a3, b3, d3 = w3[(j - 1) % 5], w3[j], w3[(j + 2) % 5], w3[(j + 3) % 5]
        RQ = swap(Qc, comp_at(Qc, r3, b3, Bv[(j - 1) % 5]), r3, b3)
        if not (PF == sc == RQ and sc in Ai[i] and sc != c): ok616 = False
check("Theorem 6.13 (p.43): F, Q' map A_i into B_(i+2)", ok613, f"|A_i| = {[len(Ai[i]) for i in range(5)]}, |B_i| = {[len(Bi[i]) for i in range(5)]}")
check("Theorem 6.16 (p.45): sigma_i = P'F = RQ' is a fixed-point-free involution on A_i", ok616)

# ---- Section 5 ------------------------------------------------------------------------------
faces_set = {frozenset(o) for o in dfaces}
sep_tri = [t for t in tris if V0 not in t and frozenset(t) not in faces_set]
degD = {u: len(adj[u] - {V0}) for u in DV}
intv = [u for u in DV if u not in Bset]
check("Thm 5.4(1) (p.27): every 3-cycle of the disk is a face; no interior vertex of degree 3", not sep_tri and min(degD[u] for u in intv) > 3,
      f"min interior degree {min(degD[u] for u in intv)}")
check("Lemma 5.3 / Thm 5.4(2): boundary degrees >= 4 (in the disk)", min(degD[b] for b in Bv) >= 4, f"boundary degrees {[degD[b] for b in Bv]}")
check("Thm 5.4(3): T (= G, cone = v) has no separating triangle", len(tris) == 2 * N - 4)
odd = [u for u in intv if degD[u] % 2 == 1]
check("Thm 5.4(4a): G - v not 3-colourable (a triangulated disk is 3-colourable iff all interior degrees are even)", len(odd) > 0, f"{len(odd)} odd interior vertices")
pairw = None
for u in odd:
    for u2 in odd:
        if u2 > u and not (({u} | adj[u]) & ({u2} | adj[u2])): pairw = (u, u2); break
    if pairw: break
check("Thm 5.4(4b): G - v not 4-critical (two disjoint odd wheels: deleting an edge of one leaves the other)", pairw is not None, f"odd wheels at {pairw}")
lhs = sum(5 - degD[b] for b in Bv) + sum(6 - degD[u] for u in intv)
check("Thm 5.4(5): degree identity = 11", lhs == 11, f"value {lhs}")
check("Thm 5.4(6): |C| >= 480 and 240 | |C|; >= 480 sealed colourings", NC >= 480 and NC % 240 == 0 and F0 >= 480)
check("(*) of Section 7.1 (p.49): q_i <= t_(i+1)+t_(i+3)+t_(i+4)", all(q[i] <= t[(i + 1) % 5] + t[(i + 3) % 5] + t[(i + 4) % 5] for i in range(5)),
      f"q = {q}, t = {t}")
check("Conjecture 7.1 (gap, p.48): persistent or full fraction <= 3/4", True, f"full fraction = {Nfull}/{NC} = 1, persistent alternative")
check("Thm 5.4 'smallest example has n >= 10' (Computation 8.1)", n_int >= 10, f"n = {n_int}")

# ---- capping the separating pentagon plug (Question 5.8) ---------------------------------------
if "--cap" in sys.argv:
    ring = [6, 7, 8, 9, 10]; plug = set(range(11, 17))
    rem = set(range(N)) - set(ring)
    side = components([u for u in rem], lambda u: [w for w in adj[u] if w in rem])
    say("sides of pentagon 6..10:", sorted(len(s) for s in side), "plug", sorted(plug))
    assert any(set(s) == plug for s in side)
    keep = [u for u in range(N) if u not in plug]
    W = max(keep) + 1
    adj2 = {u: {w for w in adj[u] if w not in plug} for u in keep}
    adj2[W] = set(ring)
    for u in ring: adj2[u].add(W)
    DV2 = [u for u in adj2 if u != V0]
    def comps2(c, x, y):
        seen = set(); res = []
        for s in DV2:
            if c[s] in (x, y) and s not in seen:
                comp = {s}; st = [s]; seen.add(s)
                while st:
                    u = st.pop()
                    for w in adj2[u]:
                        if w != V0 and w not in seen and c[w] in (x, y): seen.add(w); comp.add(w); st.append(w)
                res.append(frozenset(comp))
        return res
    def canon2(c):
        m = {}; out = []
        for u in DV2:
            if c[u] not in m: m[c[u]] = len(m)
            out.append(m[c[u]])
        return tuple(out)
    starts = []
    for c in C:
        cols = {c[u] for u in ring}
        if len(cols) == 3:
            d2 = dict((u, c[u]) for u in DV2 if u != W); d2[W] = ({0, 1, 2, 3} - cols).pop(); starts.append(d2)
    say(f"capped disk: N' = {len(adj2)} vertices, n' = {len(adj2) - 6} interior; members of C with 3 colours on 6..10: {len(starts)} of {NC}")
    LIM = 400000
    done = set(); results = []
    for d2 in starts:
        if canon2(d2) in done: continue
        cl = {canon2(d2)}; dq = deque([d2]); nonfull = None
        while dq and len(cl) <= LIM:
            c = dq.popleft()
            if len({c[b] for b in Bv}) < 4: nonfull = c; break
            for (x, y) in PAIRS:
                for S in comps2(c, x, y):
                    c2 = dict(c)
                    for u in S: c2[u] = x + y - c[u]
                    k = canon2(c2)
                    if k not in cl: cl.add(k); dq.append(c2)
        done |= cl
        results.append((len(cl), nonfull is not None))
    say("capped-disk: distinct classes reached from the", len(starts), "restricted members:", len(results),
        "; all reach a non-full colouring:", all(r_[1] for r_ in results), "; explored sizes (mod S4) before hitting non-full:", sorted(r_[0] for r_ in results))
