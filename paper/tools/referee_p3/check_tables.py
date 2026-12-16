"""Referee P3: independent check of the appendix of paper3_counterexample.tex.

Reads ONLY replication/paper/paper3_tables.tex (the printed appendix), not the witness file.
Usage: python -I check_tables.py <path-to-paper3_tables.tex>
"""
import sys, re, itertools
from collections import deque

src = open(sys.argv[1], encoding="utf-8").read()

# ---------- parse rotation system ----------
rot = {}
for m in re.finditer(r"^(\d+)(?: \(\$[^$]*\$\))? & (\d+) & ([\d, ]+)\\\\", src, re.M):
    x, d, nb = int(m.group(1)), int(m.group(2)), [int(t) for t in m.group(3).split(",")]
    assert x not in rot
    assert len(nb) == d, ("degree column wrong", x)
    rot[x] = nb
n = len(rot)
assert sorted(rot) == list(range(n))
adj = {x: set(rot[x]) for x in rot}
E = set()
for x in rot:
    assert len(adj[x]) == len(rot[x]), ("repeated neighbour", x)
    assert x not in adj[x]
    for y in rot[x]:
        assert x in adj[y], ("asymmetric", x, y)
        E.add((min(x, y), max(x, y)))
print("V", n, "E", len(E), "3V-6", 3 * n - 6)

# ---------- faces by rotation (orientation as printed) ----------
pos = {x: {y: i for i, y in enumerate(rot[x])} for x in rot}
def succ(x, y):  # next neighbour of x after y in printed cyclic order
    r = rot[x]; return r[(pos[x][y] + 1) % len(r)]
darts = {(x, y) for x in rot for y in rot[x]}
faces = []; used = set()
for d in sorted(darts):
    if d in used: continue
    f = []; cur = d
    while cur not in used:
        used.add(cur); f.append(cur[0])
        x, y = cur
        cur = (y, succ(y, x))  # standard face tracing (one convention)
    faces.append(f)
fl = sorted(len(f) for f in faces)
print("faces", len(faces), "face sizes", set(fl), "Euler", n - len(E) + len(faces))
# alternative convention (pred) to make orientation question explicit
def pred(x, y):
    r = rot[x]; return r[(pos[x][y] - 1) % len(r)]
used = set(); faces2 = []
for d in sorted(darts):
    if d in used: continue
    f = []; cur = d
    while cur not in used:
        used.add(cur); f.append(cur[0]); x, y = cur; cur = (y, pred(y, x))
    faces2.append(f)
print("faces (other convention)", len(faces2), set(len(f) for f in faces2))
# every link is a cycle in the printed order: consecutive neighbours adjacent
linkok = all(rot[x][(i + 1) % len(rot[x])] in adj[rot[x][i]] for x in rot for i in range(len(rot[x])))
print("printed cyclic orders are cycles of the link:", linkok)
tris = {frozenset(f) for f in faces if len(f) == 3}

deg = {x: len(rot[x]) for x in rot}
from collections import Counter
print("degree sequence", sorted(Counter(deg.values()).items()))
print("min degree", min(deg.values()))
v = 0; ring = [1, 2, 3, 4, 5]; P = [6, 7, 8, 9, 10]; U = [11, 12, 13, 14, 15]; z = 16
print("deg v", deg[0], "ring degs", [deg[r] for r in ring], "p degs", [deg[p] for p in P], "u degs", [deg[u] for u in U], "z", deg[z])
print("rot[v]", rot[0])

# ---------- connectivity ----------
def comps_without(S):
    S = set(S); seen = set(); out = []
    for s in range(n):
        if s in S or s in seen: continue
        c = [s]; seen.add(s); i = 0
        while i < len(c):
            for y in adj[c[i]]:
                if y not in S and y not in seen: seen.add(y); c.append(y)
            i += 1
        out.append(c)
    return out
sep3 = [t for t in itertools.combinations(range(n), 3)
        if all(b in adj[a] for a, b in itertools.combinations(t, 2)) and frozenset(t) not in tris]
print("non-facial triangles", sep3)
# 4-cycles that separate
sep4 = 0
for a in range(n):
    for b in adj[a]:
        for c in adj[b]:
            if c in (a,): continue
            for d in adj[c] & adj[a]:
                if d in (a, b, c): continue
                if len(comps_without((a, b, c, d))) > 1: sep4 += 1
print("separating 4-cycles (directed count)", sep4)
# vertex connectivity by unit-capacity flow, all non-adjacent pairs
def maxflow(s, t, cap=6):
    # vertex split: node x -> (x,0) in, (x,1) out
    flow = {}
    def res(u, w):
        return capf(u, w) - flow.get((u, w), 0) + flow.get((w, u), 0) * 0
    # simpler: build explicit residual graph
    g = {}
    def add(u, w, c):
        g.setdefault(u, {}); g.setdefault(w, {})
        g[u][w] = g[u].get(w, 0) + c; g[w].setdefault(u, 0)
    INF = 99
    for x in range(n):
        add((x, 0), (x, 1), INF if x in (s, t) else 1)
        for y in adj[x]: add((x, 1), (y, 0), INF)
    f = 0; S = (s, 1); T = (t, 0)
    while f < cap:
        par = {S: None}; dq = deque([S])
        while dq and T not in par:
            u = dq.popleft()
            for w, c in g[u].items():
                if c > 0 and w not in par: par[w] = u; dq.append(w)
        if T not in par: break
        w = T
        while par[w] is not None:
            u = par[w]; g[u][w] -= 1; g[w][u] += 1; w = u
        f += 1
    return f
mn = 99; npairs = 0
for s in range(n):
    for t in range(s + 1, n):
        if t in adj[s]: continue
        npairs += 1
        mn = min(mn, maxflow(s, t, cap=6))
print("non-adjacent pairs", npairs, "min vertex-disjoint paths", mn)

# ---------- 5-cycles ----------
cyc5 = set()
for a in range(n):
    for b in adj[a]:
        if b < a: continue
        for c in adj[b]:
            if c <= a or c == b: continue
            for d in adj[c]:
                if d <= a or d in (b, c): continue
                for e in adj[d] & adj[a]:
                    if e <= a or e in (b, c, d): continue
                    cyc5.add(frozenset((a, b, c, d, e)) if False else (a, b, c, d, e))
canon = set()
for cy in cyc5:
    best = None
    for k in range(5):
        r = cy[k:] + cy[:k]
        for rr in (r, (r[0],) + tuple(reversed(r[1:]))):
            if best is None or rr < best: best = rr
    canon.add(best)
nontriv = []; cut1 = 0; conn = 0
for cy in canon:
    cs = comps_without(cy)
    if len(cs) == 1: conn += 1
    else:
        sizes = sorted(len(c) for c in cs)
        if sizes[0] == 1: cut1 += 1
        if all(s >= 2 for s in sizes): nontriv.append((cy, sizes))
print("5-cycles", len(canon), "non-separating", conn, "cut off one vertex", cut1, "nontrivial", nontriv)

# ---------- patch, dist ----------
def bfs(s):
    D = {s: 0}; dq = deque([s])
    while dq:
        x = dq.popleft()
        for y in adj[x]:
            if y not in D: D[y] = D[x] + 1; dq.append(y)
    return D
print("dist(v,z)", bfs(0)[16], "dist(z,ring)", min(bfs(16)[r] for r in ring))
pf = all(frozenset((z, U[i], U[(i + 1) % 5])) in tris and frozenset((U[i], U[(i + 1) % 5], P[i])) in tris
         and frozenset((U[(i + 1) % 5], P[i], P[(i + 1) % 5])) in tris for i in range(5))
print("patch faces present as stated:", pf)
pf2 = all(frozenset((U[i], U[(i + 1) % 5], P[i])) in tris for i in range(5)), all(frozenset((U[i], U[(i + 1) % 5], P[(i+1)%5])) in tris for i in range(5))
print("  u_i u_{i+1} p_i faces:", pf2[0], " u_i u_{i+1} p_{i+1} faces:", pf2[1])
# Birkhoff diamonds: 4 vertices of degree 5 forming two adjacent triangles (faces), 6-ring induced
dia = set()
for t1 in tris:
    for t2 in tris:
        if len(t1 & t2) == 2:
            Q = t1 | t2
            if all(deg[x] == 5 for x in Q):
                ringv = set().union(*(adj[x] for x in Q)) - Q
                if len(ringv) == 6:
                    dia.add(frozenset(Q))
print("Birkhoff-diamond-like sets (4 deg-5 vertices, 2 faces, 6 outside neighbours)", len(dia),
      "in patch", sum(1 for q in dia if q <= set(U + [z])), "containing v", sum(1 for q in dia if 0 in q))

# ---------- colourings ----------
cols = re.findall(r"^\$([XY])_\{(\d)\}\$ & \\texttt\{([abcd ]+)\}\\\\", src, re.M)
named = {}
for t, j, s in cols:
    s = s.replace(" ", ""); assert len(s) == n - 1
    named[t + j] = {i + 1: "abcd".index(ch) for i, ch in enumerate(s)}
print("parsed colourings", list(named))
V = list(range(1, n))
Kedges = [(a, b) for a, b in E if a != 0 and b != 0]
print("edges of K", len(Kedges))
def norm(col):
    m = {}; return tuple(m.setdefault(col[x], len(m)) for x in V)
def proper(col): return all(col[a] != col[b] for a, b in Kedges)
def bad(col): return len({col[r] for r in ring}) == 4
for k, c in named.items():
    assert proper(c), k
print("all ten proper:", True, " all ten bad:", all(bad(c) for c in named.values()))
print("distinct mod names:", len({norm(c) for c in named.values()}))
def chains(col):
    out = {}
    for c1, c2 in itertools.combinations(range(4), 2):
        seen = set(); L = []
        for s in V:
            if col[s] in (c1, c2) and s not in seen:
                comp = [s]; seen.add(s); i = 0
                while i < len(comp):
                    for y in adj[comp[i]]:
                        if y != 0 and y not in seen and col[y] in (c1, c2): seen.add(y); comp.append(y)
                    i += 1
                L.append(comp)
        out[(c1, c2)] = L
    return out
def nbrs(t):
    col = dict(zip(V, t)); res = set()
    for (c1, c2), L in chains(col).items():
        for comp in L:
            c = dict(col)
            for x in comp: c[x] = c1 + c2 - col[x]
            res.add(norm(c))
    res.discard(t)
    return res
start = norm(named["X0"])
seen = {start}; dq = deque([start])
while dq:
    t = dq.popleft()
    for u in nbrs(t):
        if u not in seen: seen.add(u); dq.append(u)
cls = seen
print("class of X0 size", len(cls), "all proper", all(proper(dict(zip(V, t))) for t in cls),
      "all bad", all(bad(dict(zip(V, t))) for t in cls),
      "listed in class", sum(norm(c) in cls for c in named.values()))
# closure check without BFS shortcut: every Kempe change of every member stays inside
print("closed:", all(nbrs(t) <= cls for t in cls))
# switch graph
G2 = {t: nbrs(t) for t in cls}
ne = sum(len(s) for s in G2.values()) // 2
print("switch graph edges", ne, "degree distribution", Counter(len(s) for s in G2.values()))
# chain/cycle counts
for t in sorted(cls):
    col = dict(zip(V, t)); ch = chains(col)
    nch = sum(len(L) for L in ch.values())
    beta = 0
    for (c1, c2), L in ch.items():
        nv = sum(len(c) for c in L); ne_ = sum(1 for a, b in Kedges if col[a] in (c1, c2) and col[b] in (c1, c2))
        beta += ne_ - nv + len(L)
    miss = [sorted(c) for L in ch.values() for c in L if not set(c) & set(ring)]
    nm = [k for k, c in named.items() if norm(c) == t]
    print(" member", nm or "-", "chains", nch, "cycle rank", beta, "chains-beta", nch - beta, "ring-missing", miss)
# Euler lemma check 3|V(K)|-|E(K)|
print("3|V(K)|-|E(K)| =", 3 * (n - 1) - len(Kedges))
# boundary words
def word(c, S): return "".join("abcd"[c[x]] for x in S)
def canonw(s):
    m = {}; return "".join("abcd"[m.setdefault(ch, len(m))] for ch in s)
for k, c in named.items():
    print(" ", k, word(c, ring), word(c, P), word(c, U), word(c, [z]))
# text claim: at X_j ring reads abacd from r_{-j}, inner pentagon dbabc from p_{-j} (up to permutation)
def readfrom(c, S, j): return "".join("abcd"[c[S[(i - j) % 5]]] for i in range(5))
okX = all(canonw(readfrom(named["X%d" % j], ring, j) + readfrom(named["X%d" % j], P, j)) == canonw("abacd" + "dbabc") for j in range(5))
okY = all(canonw(readfrom(named["Y%d" % j], ring, j) + readfrom(named["Y%d" % j], P, j)) == canonw("acdab" + "bcdcd") for j in range(5))
print("ring/pentagon words from r_{-j}: X", okX, "Y", okY)
okX2 = all(canonw(readfrom(named["X%d" % j], ring, -j) + readfrom(named["X%d" % j], P, -j)) == canonw("abacd" + "dbabc") for j in range(5))
print("  (reading from r_{+j} instead: X", okX2, ")")
# X_j ring-missing chain is {z,u_j}
for j in range(5):
    ch = chains(named["X%d" % j]); miss = [sorted(c) for L in ch.values() for c in L if not set(c) & set(ring)]
    print(" X%d ring-missing" % j, miss, "expected", sorted([16, 11 + j]))
# 20-cycle + antipodal chords structure
deg3 = [t for t in cls if len(G2[t]) == 3]
H = {t: set(G2[t]) for t in cls}
chords = set()
for t in deg3:
    for u in G2[t]:
        if len(G2[u]) == 3: chords.add(frozenset((t, u)))
print("edges between degree-3 members", len(chords))
for e in chords:
    a, b = tuple(e); H[a].discard(b); H[b].discard(a)
cyc_ok = all(len(s) == 2 for s in H.values())
# walk cycle
t0 = next(iter(cls)); order = [t0]; prev = None; cur = t0
while True:
    nxt = [u for u in H[cur] if u != prev][0]
    if nxt == t0: break
    order.append(nxt); prev, cur = cur, nxt
print("after removing chords: 2-regular", cyc_ok, "single cycle length", len(order))
idx = {t: i for i, t in enumerate(order)}
print("chords antipodal:", all(abs(idx[a] - idx[b]) == 10 for a, b in (tuple(e) for e in chords)))
# check the printed 20-cycle order X0 Y0 X1* Y1* X2 Y2 ...
lab = {norm(c): k for k, c in named.items()}
def star(j):
    col = dict(named["X%d" % j])
    for x in (16, 11 + j):
        pass
    ch = chains(col)
    for (c1, c2), L in ch.items():
        for comp in L:
            if sorted(comp) == sorted([16, 11 + j]):
                for x in comp: col[x] = c1 + c2 - col[x]
                return norm(col)
Xs = {j: star(j) for j in range(5)}
for j in range(5): lab[Xs[j]] = "X%d*" % j
for j in range(5):
    ys = [u for u in G2[Xs[j]] if u != norm(named["X%d" % j]) and u not in (norm(named["Y%d" % i]) for i in range(5))]
    listedY = [lab[u] for u in G2[Xs[j]] if u in (norm(named["Y%d" % i]) for i in range(5))]
    for u in ys: lab.setdefault(u, "Y%d*" % j)
    print(" X%d* nbrs:" % j, sorted(lab.get(u, "?") for u in G2[Xs[j]]))
printed = "X0 Y0 X1* Y1* X2 Y2 X3* Y3* X4 Y4 X0* Y0* X1 Y1 X2* Y2* X3 Y3 X4* Y4*".split()
inv = {l: t for t, l in lab.items()}
print("all 20 labelled", len(inv) == 20 and set(inv.values()) == cls)
okc = all(inv[printed[(i + 1) % 20]] in G2[inv[printed[i]]] for i in range(20))
print("printed 20-cycle is a cycle of the switch graph:", okc)
print("printed chords X_j X_j* are switch edges:", all(inv["X%d*" % j] in G2[inv["X%d" % j]] for j in range(5)),
      "antipodal in printed cycle:", all(abs(printed.index("X%d" % j) - printed.index("X%d*" % j)) == 10 for j in range(5)))
# Y_j* agrees with a listed Y outside patch
patch = {11, 12, 13, 14, 15, 16}
for j in range(5):
    t = inv["Y%d*" % j]
    ag = [k for k in named if k[0] == "Y" and all(t[V.index(x)] == norm(named[k])[V.index(x)] for x in V if x not in patch)]
    # need comparisons up to renaming: compare normalised restricted strings
    def nr(tt): m = {}; return tuple(m.setdefault(tt[V.index(x)], len(m)) for x in V if x not in patch)
    ag = [k for k in named if k[0] == "Y" and nr(t) == nr(norm(named[k]))]
    print(" Y%d* agrees outside patch with" % j, ag)

# ---------- Kempe-Kittell certificate ----------
mo = re.search(r"order & ([\d, ]+)\\\\", src); order = [int(x) for x in mo.group(1).split(",")]
mt = re.search(r"target & \\texttt\{([RGBY ]+)\}", src); target = mt.group(1).replace(" ", "")
print("order length", len(order), "distinct", len(set(order)), "target length", len(target))
rem = set(range(n)); okl = okmin = True
for i, x in enumerate(order[:-1]):
    dd = {y: len(adj[y] & rem) for y in rem}
    # lowest label among remaining with degree<=5: labels = positions; remaining = order[i:]
    low = next(y for y in order[i:] if dd[y] <= 5)
    if low != x: okl = False; print("  lowest-label fails at", i, x, low)
    if dd[x] != min(dd.values()): okmin = False
    rem.discard(x)
print("last vertex", order[-1], "lowest-label rule reproduces order:", okl, "every pick min degree:", okmin)
col = {}; impasse = False
for x in reversed(order):
    if x == 0: break
    used = {col[y] for y in adj[x] if y in col}
    free = [c for c in "RGBY" if c not in used]
    if not free: impasse = True; break
    col[x] = free[0]
print("no impasse before v:", not impasse, "all 80 coloured:", len(col) == 80)
print("equals printed target:", "".join(col[i] for i in range(1, 81)) == target)
tc = {i: "RGBY".index(target[i - 1]) for i in range(1, 81)}
print("target proper", proper(tc), "bad", bad(tc), "in class of X0", norm(tc) in cls)
print("colours seen by v at the end:", sorted({target[r - 1] for r in ring}))
